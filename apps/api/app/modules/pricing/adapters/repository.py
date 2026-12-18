"""Async SQLAlchemy repository for registrar metadata and neutral price comparison."""

from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal

import sqlalchemy as sa
from sqlalchemy import column, select, table
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.modules.pricing.adapters.models import (
    DomainPriceModel,
    RegistrarModel,
    RegistrarPriceModel,
)
from app.modules.pricing.core.calculator import (
    PriceComparisonResult,
    RegistrarQuote,
    RegistrarSummary,
    build_price_comparison,
    compute_three_year_cost,
)

_DOMAINS_REF = table(
    "domains",
    column("id", sa.BigInteger),
    column("name", sa.String),
    column("tld", sa.String),
    column("is_premium", sa.Boolean),
)


class SqlAlchemyPricingRepository:
    """Reads registrar and pricing rows from PostgreSQL."""

    def __init__(
        self,
        session_factory: async_sessionmaker[AsyncSession],
        *,
        allow_demo: bool,
    ) -> None:
        self._session_factory = session_factory
        self._allow_demo = allow_demo

    async def list_registrars(self) -> list[RegistrarSummary]:
        async with self._session_factory() as session:
            stmt = select(RegistrarModel).where(RegistrarModel.active.is_(True))
            if not self._allow_demo:
                stmt = stmt.where(RegistrarModel.is_demo.is_(False))
            stmt = stmt.order_by(RegistrarModel.name.asc())
            rows = (await session.execute(stmt)).scalars().all()
            return [
                RegistrarSummary(
                    slug=r.slug,
                    name=r.name,
                    website_url=r.website_url,
                    pricing_source_label=r.pricing_source_label,
                    supported_tlds=tuple(r.supported_tlds),
                    verified_features=tuple(r.verified_features),
                    is_demo=r.is_demo,
                    active=r.active,
                )
                for r in rows
            ]

    async def list_extension_comparison(
        self, *, tld: str | None = None
    ) -> list[PriceComparisonResult]:
        async with self._session_factory() as session:
            reg_stmt = select(RegistrarModel).where(RegistrarModel.active.is_(True))
            if not self._allow_demo:
                reg_stmt = reg_stmt.where(RegistrarModel.is_demo.is_(False))
            registrars = {r.id: r for r in (await session.execute(reg_stmt)).scalars().all()}
            if not registrars:
                return []

            price_stmt = select(RegistrarPriceModel).where(
                RegistrarPriceModel.registrar_id.in_(registrars.keys())
            )
            if tld is not None:
                norm_tld = tld.lower() if tld.startswith(".") else f".{tld.lower()}"
                price_stmt = price_stmt.where(RegistrarPriceModel.tld == norm_tld)
            price_rows = (await session.execute(price_stmt)).scalars().all()

            grouped: dict[str, dict[int, dict[str, RegistrarPriceModel]]] = {}
            for row in price_rows:
                grouped.setdefault(row.tld, {}).setdefault(row.registrar_id, {})[row.operation] = (
                    row
                )

            comparisons: list[PriceComparisonResult] = []
            for ext, per_reg in sorted(grouped.items()):
                quotes: list[RegistrarQuote] = []
                for reg_id, ops in per_reg.items():
                    reg = registrars[reg_id]
                    reg_op = ops.get("register")
                    renew_op = ops.get("renew")
                    transfer_op = ops.get("transfer")
                    if reg_op is None and renew_op is None:
                        continue

                    min_years = reg_op.min_years if reg_op is not None else 1
                    reg_price = reg_op.price if reg_op is not None else None
                    renew_price = renew_op.price if renew_op is not None else None
                    transfer_price = transfer_op.price if transfer_op is not None else None
                    updated_at = max(
                        (op.updated_at for op in ops.values()),
                        default=datetime.now(UTC),
                    )
                    source = reg_op.source if reg_op is not None else "unknown"

                    quotes.append(
                        RegistrarQuote(
                            registrar_slug=reg.slug,
                            registrar_name=reg.name,
                            tld=ext,
                            registration_price=reg_price,
                            renewal_price=renew_price,
                            transfer_price=transfer_price,
                            three_year_cost=compute_three_year_cost(
                                reg_price, renew_price, min_years=min_years
                            ),
                            currency=reg_op.currency if reg_op is not None else "USD",
                            min_years=min_years,
                            is_premium=False,
                            is_promo=reg_op.is_promo if reg_op is not None else False,
                            promo_note=reg_op.promo_note if reg_op is not None else None,
                            features=tuple(reg.verified_features),
                            source=source,
                            updated_at=updated_at,
                            is_demo=reg.is_demo,
                        )
                    )
                if quotes:
                    comparisons.append(build_price_comparison(ext, quotes))
            return comparisons

    async def get_domain_price_comparison(
        self, *, domain_name: str
    ) -> PriceComparisonResult | None:
        async with self._session_factory() as session:
            dom_row = (
                await session.execute(
                    select(
                        _DOMAINS_REF.c.id,
                        _DOMAINS_REF.c.name,
                        _DOMAINS_REF.c.tld,
                        _DOMAINS_REF.c.is_premium,
                    ).where(_DOMAINS_REF.c.name == domain_name.lower())
                )
            ).first()
            if dom_row is None:
                return None

            domain_id = int(dom_row.id)
            domain_tld = str(dom_row.tld)
            domain_is_premium = bool(dom_row.is_premium)

            reg_stmt = select(RegistrarModel).where(RegistrarModel.active.is_(True))
            if not self._allow_demo:
                reg_stmt = reg_stmt.where(RegistrarModel.is_demo.is_(False))
            registrars = {r.id: r for r in (await session.execute(reg_stmt)).scalars().all()}
            if not registrars:
                return build_price_comparison(str(dom_row.name), [])

            std_rows = (
                (
                    await session.execute(
                        select(RegistrarPriceModel).where(
                            RegistrarPriceModel.registrar_id.in_(registrars.keys()),
                            RegistrarPriceModel.tld == domain_tld,
                        )
                    )
                )
                .scalars()
                .all()
            )
            std_map: dict[int, dict[str, RegistrarPriceModel]] = {}
            for row in std_rows:
                std_map.setdefault(row.registrar_id, {})[row.operation] = row

            dom_rows = (
                (
                    await session.execute(
                        select(DomainPriceModel).where(
                            DomainPriceModel.domain_id == domain_id,
                            DomainPriceModel.registrar_id.in_(registrars.keys()),
                        )
                    )
                )
                .scalars()
                .all()
            )
            dom_map: dict[int, dict[str, DomainPriceModel]] = {}
            for dom_price_row in dom_rows:
                dom_map.setdefault(dom_price_row.registrar_id, {})[dom_price_row.operation] = (
                    dom_price_row
                )

            quotes: list[RegistrarQuote] = []
            for reg_id, reg in registrars.items():
                if domain_tld not in reg.supported_tlds:
                    continue
                std_ops = std_map.get(reg_id, {})
                dom_ops = dom_map.get(reg_id, {})
                if not std_ops and not dom_ops:
                    continue

                reg_override = dom_ops.get("register")
                renew_override = dom_ops.get("renew")
                transfer_override = dom_ops.get("transfer")

                std_reg = std_ops.get("register")
                std_renew = std_ops.get("renew")
                std_transfer = std_ops.get("transfer")

                reg_price: Decimal | None = (
                    reg_override.price
                    if reg_override is not None
                    else (std_reg.price if std_reg is not None else None)
                )
                renew_price: Decimal | None = (
                    renew_override.price
                    if renew_override is not None
                    else (std_renew.price if std_renew is not None else None)
                )
                transfer_price: Decimal | None = (
                    transfer_override.price
                    if transfer_override is not None
                    else (std_transfer.price if std_transfer is not None else None)
                )
                min_years = std_reg.min_years if std_reg is not None else 1
                is_premium = (
                    reg_override.is_premium if reg_override is not None else domain_is_premium
                )
                source = (
                    reg_override.source
                    if reg_override is not None
                    else (std_reg.source if std_reg is not None else "unknown")
                )
                updated_at = (
                    reg_override.updated_at
                    if reg_override is not None
                    else (std_reg.updated_at if std_reg is not None else datetime.now(UTC))
                )

                quotes.append(
                    RegistrarQuote(
                        registrar_slug=reg.slug,
                        registrar_name=reg.name,
                        tld=domain_tld,
                        registration_price=reg_price,
                        renewal_price=renew_price,
                        transfer_price=transfer_price,
                        three_year_cost=compute_three_year_cost(
                            reg_price, renew_price, min_years=min_years
                        ),
                        currency=std_reg.currency if std_reg is not None else "USD",
                        min_years=min_years,
                        is_premium=is_premium,
                        is_promo=std_reg.is_promo if std_reg is not None else False,
                        promo_note=std_reg.promo_note if std_reg is not None else None,
                        features=tuple(reg.verified_features),
                        source=source,
                        updated_at=updated_at,
                        is_demo=reg.is_demo,
                    )
                )
            return build_price_comparison(str(dom_row.name), quotes)
