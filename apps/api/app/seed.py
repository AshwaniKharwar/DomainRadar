"""Idempotent database seeder for M1 demo catalog."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.modules.affiliates.adapters.models import AffiliateLinkModel
from app.modules.discovery import (
    SEED_EXTENSIONS,
    SEED_INDUSTRIES,
    SEED_REGISTRARS,
    build_demo_domain_specs,
)
from app.modules.domains.adapters.models import (
    DomainAvailabilityCheckModel,
    DomainAvailabilityModel,
    DomainIndustryModel,
    DomainModel,
    ExtensionModel,
    IndustryModel,
    KeywordModel,
)
from app.modules.pricing import compute_three_year_cost
from app.modules.pricing.adapters.models import (
    DomainPriceModel,
    PriceHistoryModel,
    RegistrarModel,
    RegistrarPriceModel,
)
from app.modules.scoring import (
    DEFAULT_WEIGHTS,
    ScoringFactorsInput,
    compute_domain_score,
)
from app.modules.scoring.adapters.models import DomainScoreModel, ScoringWeightSetModel


async def seed_demo_catalog(session_factory: async_sessionmaker[AsyncSession]) -> dict[str, int]:
    """Idempotently seed demo extensions, industries, registrars, prices, and 240 domains."""
    now = datetime.now(UTC)
    specs = build_demo_domain_specs()

    async with session_factory() as session:
        weight_set = (
            await session.execute(
                select(ScoringWeightSetModel).where(ScoringWeightSetModel.version == "v1-default")
            )
        ).scalar_one_or_none()
        if weight_set is None:
            session.add(
                ScoringWeightSetModel(
                    version="v1-default",
                    weights=dict(DEFAULT_WEIGHTS),
                    is_active=True,
                )
            )

        ext_min_years: dict[str, int] = {}
        for ext in SEED_EXTENSIONS:
            ext_min_years[ext.tld] = ext.min_years
            existing_ext = (
                await session.execute(select(ExtensionModel).where(ExtensionModel.tld == ext.tld))
            ).scalar_one_or_none()
            if existing_ext is None:
                session.add(
                    ExtensionModel(
                        tld=ext.tld,
                        label=ext.label,
                        category=ext.category,
                        min_years=ext.min_years,
                        quality_score=ext.quality_score,
                        active=True,
                    )
                )

        industry_by_slug: dict[str, IndustryModel] = {}
        for order, ind in enumerate(SEED_INDUSTRIES):
            existing_ind = (
                await session.execute(select(IndustryModel).where(IndustryModel.slug == ind.slug))
            ).scalar_one_or_none()
            if existing_ind is None:
                existing_ind = IndustryModel(
                    slug=ind.slug,
                    name=ind.name,
                    description=ind.description,
                    related_slugs=list(ind.related_slugs),
                    min_index_domains=10,
                    sort_order=order,
                    active=True,
                )
                session.add(existing_ind)
                await session.flush()
            industry_by_slug[ind.slug] = existing_ind

            for kw in ind.keywords:
                kw_exists = (
                    await session.execute(
                        select(KeywordModel).where(
                            KeywordModel.industry_id == existing_ind.id,
                            KeywordModel.domain_id.is_(None),
                            KeywordModel.keyword == kw,
                        )
                    )
                ).scalar_one_or_none()
                if kw_exists is None:
                    session.add(
                        KeywordModel(
                            keyword=kw,
                            industry_id=existing_ind.id,
                            domain_id=None,
                            source="demo",
                        )
                    )

        registrar_by_slug: dict[str, RegistrarModel] = {}
        for reg in SEED_REGISTRARS:
            existing_reg = (
                await session.execute(select(RegistrarModel).where(RegistrarModel.slug == reg.slug))
            ).scalar_one_or_none()
            if existing_reg is None:
                existing_reg = RegistrarModel(
                    slug=reg.slug,
                    name=reg.name,
                    website_url=reg.website_url,
                    pricing_source_label="Demo sample pricing",
                    supported_tlds=list(reg.supported_tlds),
                    verified_features=list(reg.verified_features),
                    active=True,
                    is_demo=True,
                )
                session.add(existing_reg)
                await session.flush()
            registrar_by_slug[reg.slug] = existing_reg

            aff_exists = (
                await session.execute(
                    select(AffiliateLinkModel).where(
                        AffiliateLinkModel.registrar_id == existing_reg.id
                    )
                )
            ).scalar_one_or_none()
            if aff_exists is None:
                host = reg.website_url.replace("https://", "").split("/", 1)[0]
                session.add(
                    AffiliateLinkModel(
                        registrar_id=existing_reg.id,
                        network="demo",
                        affiliate_id="demo-aff",
                        url_template=f"{reg.website_url}/search?q={{domain}}",
                        allowed_hosts=[host],
                        tracking_params={},
                        active=False,
                    )
                )

            for tld, (reg_p, ren_p, xfer_p, is_promo, promo_note) in reg.prices.items():
                min_yrs = ext_min_years.get(tld, 1)
                for op, amount in (("register", reg_p), ("renew", ren_p), ("transfer", xfer_p)):
                    rp = (
                        await session.execute(
                            select(RegistrarPriceModel).where(
                                RegistrarPriceModel.registrar_id == existing_reg.id,
                                RegistrarPriceModel.tld == tld,
                                RegistrarPriceModel.operation == op,
                            )
                        )
                    ).scalar_one_or_none()
                    if rp is None:
                        session.add(
                            RegistrarPriceModel(
                                registrar_id=existing_reg.id,
                                tld=tld,
                                operation=op,
                                price=amount,
                                currency="USD",
                                min_years=min_yrs,
                                is_promo=is_promo if op == "register" else False,
                                promo_note=promo_note if op == "register" else None,
                                source="demo",
                                updated_at=now,
                            )
                        )
                        session.add(
                            PriceHistoryModel(
                                registrar_id=existing_reg.id,
                                domain_id=None,
                                tld=tld,
                                operation=op,
                                price=amount,
                                currency="USD",
                                source="demo",
                                checked_at=now,
                            )
                        )

        best_by_tld: dict[str, tuple[Decimal, Decimal, Decimal, str, str]] = {}
        for ext in SEED_EXTENSIONS:
            candidates: list[tuple[Decimal, Decimal, Decimal, str, str]] = []
            for reg in SEED_REGISTRARS:
                if ext.tld not in reg.prices:
                    continue
                reg_p, ren_p, _xfer, _promo, _note = reg.prices[ext.tld]
                three_yr = compute_three_year_cost(reg_p, ren_p, min_years=ext.min_years)
                if three_yr is not None:
                    candidates.append((reg_p, ren_p, three_yr, reg.slug, reg.name))
            if candidates:
                candidates.sort(key=lambda c: (c[0], c[2], c[3]))
                best_reg_p = candidates[0][0]
                best_ren_p = min(c[1] for c in candidates)
                best_3yr = min(c[2] for c in candidates)
                best_slug = candidates[0][3]
                best_name = candidates[0][4]
                best_by_tld[ext.tld] = (best_reg_p, best_ren_p, best_3yr, best_slug, best_name)

        created_domains = 0
        for spec in specs:
            existing_dom = (
                await session.execute(select(DomainModel).where(DomainModel.name == spec.name))
            ).scalar_one_or_none()
            if existing_dom is not None:
                continue

            tld_best = best_by_tld.get(spec.tld)
            dom_best_reg: Decimal | None = None
            dom_best_ren: Decimal | None = None
            dom_best_3yr: Decimal | None = None
            dom_best_slug: str | None = None
            dom_best_name: str | None = None
            if spec.is_premium and spec.premium_price_usd is not None and tld_best is not None:
                dom_best_reg = spec.premium_price_usd
                dom_best_ren = tld_best[1]
                dom_best_3yr = compute_three_year_cost(
                    dom_best_reg, dom_best_ren, min_years=ext_min_years.get(spec.tld, 1)
                )
                dom_best_slug = tld_best[3]
                dom_best_name = tld_best[4]
            elif tld_best is not None:
                dom_best_reg, dom_best_ren, dom_best_3yr, dom_best_slug, dom_best_name = tld_best

            score_res = compute_domain_score(
                ScoringFactorsInput(
                    sld=spec.sld,
                    tld=spec.tld,
                    best_reg_price_usd=dom_best_reg,
                    brandability=spec.brandability,
                    memorability=spec.memorability,
                    industry_relevance=spec.industry_relevance,
                    trend_relevance=None,
                ),
                weights_version="v1-default",
                model="deterministic-demo",
                prompt_version="demo-v1",
                subjective_method="demo",
            )

            created_ts = now - timedelta(days=spec.days_ago)
            dom_row = DomainModel(
                name=spec.name,
                sld=spec.sld,
                tld=spec.tld,
                length=len(spec.sld),
                word_count=spec.word_count,
                has_numbers=spec.has_numbers,
                has_hyphens=spec.has_hyphens,
                is_featured=spec.is_featured,
                is_hidden=False,
                summary=spec.summary,
                pronunciation_guide=spec.pronunciation_guide,
                use_cases=list(spec.use_cases),
                availability_status=spec.availability_status,
                availability_checked_at=now,
                availability_source="demo",
                score_total=score_res.total,
                best_reg_price_usd=dom_best_reg,
                best_renew_price_usd=dom_best_ren,
                best_three_year_cost_usd=dom_best_3yr,
                cheapest_registrar_slug=dom_best_slug,
                cheapest_registrar_name=dom_best_name,
                is_premium=spec.is_premium,
                is_demo=True,
                created_at=created_ts,
            )
            session.add(dom_row)
            await session.flush()
            created_domains += 1

            for ind_slug in spec.industry_slugs:
                ind_row = industry_by_slug.get(ind_slug)
                if ind_row is not None:
                    session.add(DomainIndustryModel(domain_id=dom_row.id, industry_id=ind_row.id))

            for kw in spec.keywords:
                session.add(
                    KeywordModel(
                        keyword=kw,
                        industry_id=industry_by_slug[spec.industry_slugs[0]].id,
                        domain_id=dom_row.id,
                        source="demo",
                    )
                )

            session.add(
                DomainScoreModel(
                    domain_id=dom_row.id,
                    total=score_res.total,
                    label=score_res.label,
                    weights_version=score_res.weights_version,
                    model=score_res.model,
                    prompt_version=score_res.prompt_version,
                    trend_active=score_res.trend_active,
                    factors=[
                        {
                            "key": f.key,
                            "label": f.label,
                            "raw_score": f.raw_score,
                            "base_weight": f.base_weight,
                            "effective_weight": f.effective_weight,
                            "weighted_contribution": f.weighted_contribution,
                            "method": f.method,
                        }
                        for f in score_res.factors
                    ],
                    scored_at=now,
                )
            )

            session.add(
                DomainAvailabilityModel(
                    domain_id=dom_row.id,
                    status=spec.availability_status,
                    source="demo",
                    checked_at=now,
                )
            )
            session.add(
                DomainAvailabilityCheckModel(
                    domain_id=dom_row.id,
                    status=spec.availability_status,
                    source="demo",
                    checked_at=now,
                )
            )

            if spec.is_premium and spec.premium_price_usd is not None and dom_best_slug is not None:
                reg_model = registrar_by_slug[dom_best_slug]
                session.add(
                    DomainPriceModel(
                        domain_id=dom_row.id,
                        registrar_id=reg_model.id,
                        operation="register",
                        price=spec.premium_price_usd,
                        currency="USD",
                        is_premium=True,
                        source="demo",
                        updated_at=now,
                    )
                )

        await session.commit()

    return {
        "industries": len(SEED_INDUSTRIES),
        "extensions": len(SEED_EXTENSIONS),
        "registrars": len(SEED_REGISTRARS),
        "domains_created": created_domains,
        "domains_total_specs": len(specs),
    }
