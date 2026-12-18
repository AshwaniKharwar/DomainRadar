"""Async SQLAlchemy repository for domains, industries, search, and stats."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from decimal import Decimal
from typing import Any, cast

from sqlalchemy import and_, asc, desc, func, or_, select, tuple_
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.modules.domains.adapters.models import (
    DomainIndustryModel,
    DomainModel,
    IndustryModel,
    KeywordModel,
)
from app.modules.domains.core.models import (
    AvailabilitySnapshot,
    AvailabilityStatus,
    CatalogStats,
    DomainDetail,
    DomainFeedItem,
    FeedFilters,
    FeedPage,
    FeedSort,
    IndustryDetail,
    IndustrySummary,
)
from app.modules.domains.core.search import (
    KeysetCursor,
    cursor_value_for_item,
    decode_cursor,
    encode_cursor,
)
from app.modules.pricing import PricingRepository
from app.modules.scoring import DomainScoreResult, ScoreReadPort, score_label


class SqlAlchemyDomainRepository:
    """PostgreSQL implementation of DomainRepository."""

    def __init__(
        self,
        session_factory: async_sessionmaker[AsyncSession],
        pricing_repo: PricingRepository,
        score_repo: ScoreReadPort,
        *,
        allow_demo: bool,
    ) -> None:
        self._session_factory = session_factory
        self._pricing_repo = pricing_repo
        self._score_repo = score_repo
        self._allow_demo = allow_demo

    async def _load_industries_for_domains(
        self, session: AsyncSession, domain_ids: list[int]
    ) -> dict[int, tuple[tuple[str, ...], tuple[str, ...]]]:
        if not domain_ids:
            return {}
        rows = (
            await session.execute(
                select(
                    DomainIndustryModel.domain_id,
                    IndustryModel.name,
                    IndustryModel.slug,
                )
                .join(IndustryModel, IndustryModel.id == DomainIndustryModel.industry_id)
                .where(DomainIndustryModel.domain_id.in_(domain_ids))
                .order_by(IndustryModel.sort_order.asc(), IndustryModel.name.asc())
            )
        ).all()
        grouped_names: dict[int, list[str]] = {}
        grouped_slugs: dict[int, list[str]] = {}
        for dom_id, ind_name, ind_slug in rows:
            grouped_names.setdefault(int(dom_id), []).append(str(ind_name))
            grouped_slugs.setdefault(int(dom_id), []).append(str(ind_slug))
        return {
            dom_id: (tuple(grouped_names[dom_id]), tuple(grouped_slugs[dom_id]))
            for dom_id in grouped_names
        }

    def _to_feed_item(
        self,
        row: DomainModel,
        ind_map: dict[int, tuple[tuple[str, ...], tuple[str, ...]]],
    ) -> DomainFeedItem:
        names, slugs = ind_map.get(row.id, ((), ()))
        return DomainFeedItem(
            id=row.id,
            name=row.name,
            sld=row.sld,
            tld=row.tld,
            length=row.length,
            word_count=row.word_count,
            has_numbers=row.has_numbers,
            has_hyphens=row.has_hyphens,
            industries=names,
            industry_slugs=slugs,
            score_total=row.score_total,
            score_label=score_label(row.score_total) if row.score_total is not None else None,
            availability_status=cast(AvailabilityStatus, row.availability_status),
            availability_checked_at=row.availability_checked_at,
            availability_source=row.availability_source,
            best_reg_price_usd=row.best_reg_price_usd,
            best_renew_price_usd=row.best_renew_price_usd,
            best_three_year_cost_usd=row.best_three_year_cost_usd,
            cheapest_registrar_slug=row.cheapest_registrar_slug,
            cheapest_registrar_name=row.cheapest_registrar_name,
            is_premium=row.is_premium,
            is_featured=row.is_featured,
            is_demo=row.is_demo,
            created_at=row.created_at,
        )

    def _apply_sort_and_cursor(self, stmt: Any, sort: FeedSort, cursor: KeysetCursor | None) -> Any:
        col_map: dict[FeedSort, tuple[Any, bool]] = {
            "score_desc": (DomainModel.score_total, True),
            "reg_price_asc": (DomainModel.best_reg_price_usd, False),
            "renew_price_asc": (DomainModel.best_renew_price_usd, False),
            "three_year_asc": (DomainModel.best_three_year_cost_usd, False),
            "length_asc": (DomainModel.length, False),
            "recent_desc": (DomainModel.created_at, True),
        }
        col, is_desc = col_map[sort]
        stmt = stmt.where(col.is_not(None))

        if cursor is not None and cursor.value is not None:
            parsed_val: Any = cursor.value
            if sort in ("reg_price_asc", "renew_price_asc", "three_year_asc"):
                parsed_val = Decimal(str(cursor.value))
            elif sort in ("score_desc", "length_asc"):
                parsed_val = int(cursor.value)
            elif sort == "recent_desc":
                parsed_val = datetime.fromisoformat(str(cursor.value))

            if is_desc:
                stmt = stmt.where(tuple_(col, DomainModel.id) < (parsed_val, cursor.id))
            else:
                stmt = stmt.where(tuple_(col, DomainModel.id) > (parsed_val, cursor.id))

        if is_desc:
            return stmt.order_by(desc(col), desc(DomainModel.id))
        return stmt.order_by(asc(col), asc(DomainModel.id))

    async def list_feed(self, filters: FeedFilters) -> FeedPage:
        async with self._session_factory() as session:
            stmt = select(DomainModel).where(DomainModel.is_hidden.is_(False))
            if not self._allow_demo:
                stmt = stmt.where(DomainModel.is_demo.is_(False))

            if filters.available_only:
                stmt = stmt.where(DomainModel.availability_status == "available")

            if filters.pricing_tier == "standard":
                stmt = stmt.where(DomainModel.is_premium.is_(False))
            elif filters.pricing_tier == "premium":
                stmt = stmt.where(DomainModel.is_premium.is_(True))

            # Tab-specific baseline scopes
            effective_sort: FeedSort = filters.sort
            if filters.tab == "todays_picks":
                stmt = stmt.where(DomainModel.is_featured.is_(True))
            elif filters.tab == "short":
                stmt = stmt.where(DomainModel.length <= 6)
            elif filters.tab == "budget":
                stmt = stmt.where(DomainModel.best_reg_price_usd <= Decimal("15.00"))

            if filters.q:
                q_clean = filters.q.strip().lower()
                stmt = stmt.where(
                    or_(
                        DomainModel.name.ilike(f"%{q_clean}%"),
                        DomainModel.sld.ilike(f"%{q_clean}%"),
                    )
                )

            if filters.industry:
                ind_subq = (
                    select(DomainIndustryModel.domain_id)
                    .join(IndustryModel, IndustryModel.id == DomainIndustryModel.industry_id)
                    .where(IndustryModel.slug == filters.industry.lower())
                )
                stmt = stmt.where(DomainModel.id.in_(ind_subq))

            if filters.tld:
                norm_tld = (
                    filters.tld.lower()
                    if filters.tld.startswith(".")
                    else f".{filters.tld.lower()}"
                )
                stmt = stmt.where(DomainModel.tld == norm_tld)

            if filters.reg_min is not None:
                stmt = stmt.where(DomainModel.best_reg_price_usd >= filters.reg_min)
            if filters.reg_max is not None:
                stmt = stmt.where(DomainModel.best_reg_price_usd <= filters.reg_max)
            if filters.renew_min is not None:
                stmt = stmt.where(DomainModel.best_renew_price_usd >= filters.renew_min)
            if filters.renew_max is not None:
                stmt = stmt.where(DomainModel.best_renew_price_usd <= filters.renew_max)
            if filters.length_min is not None:
                stmt = stmt.where(DomainModel.length >= filters.length_min)
            if filters.length_max is not None:
                stmt = stmt.where(DomainModel.length <= filters.length_max)
            if filters.min_score is not None:
                stmt = stmt.where(DomainModel.score_total >= filters.min_score)
            if filters.word_count == "1":
                stmt = stmt.where(DomainModel.word_count == 1)
            elif filters.word_count == "2":
                stmt = stmt.where(DomainModel.word_count == 2)
            if filters.exclude_numbers:
                stmt = stmt.where(DomainModel.has_numbers.is_(False))
            if filters.exclude_hyphens:
                stmt = stmt.where(DomainModel.has_hyphens.is_(False))
            if filters.registrar:
                stmt = stmt.where(DomainModel.cheapest_registrar_slug == filters.registrar.lower())
            if filters.recently_verified_hours is not None:
                cutoff = datetime.now(UTC) - timedelta(hours=filters.recently_verified_hours)
                stmt = stmt.where(DomainModel.availability_checked_at >= cutoff)

            decoded_cursor = (
                decode_cursor(filters.cursor, effective_sort)
                if filters.cursor is not None
                else None
            )
            stmt = self._apply_sort_and_cursor(stmt, effective_sort, decoded_cursor)
            stmt = stmt.limit(filters.limit + 1)

            rows: list[DomainModel] = list((await session.execute(stmt)).scalars().all())
            has_more = len(rows) > filters.limit
            page_rows = rows[: filters.limit]

            ind_map = await self._load_industries_for_domains(session, [r.id for r in page_rows])
            items = tuple(self._to_feed_item(r, ind_map) for r in page_rows)

            next_cursor: str | None = None
            if has_more and page_rows:
                last = page_rows[-1]
                next_cursor = encode_cursor(
                    KeysetCursor(
                        sort=effective_sort,
                        value=cursor_value_for_item(
                            effective_sort,
                            score_total=last.score_total,
                            best_reg_price_usd=last.best_reg_price_usd,
                            best_renew_price_usd=last.best_renew_price_usd,
                            best_three_year_cost_usd=last.best_three_year_cost_usd,
                            length=last.length,
                            created_at=last.created_at,
                        ),
                        id=last.id,
                    )
                )

            return FeedPage(
                items=items,
                next_cursor=next_cursor,
                has_more=has_more,
                limit=filters.limit,
            )

    async def get_domain_detail(self, domain_name: str) -> DomainDetail | None:
        async with self._session_factory() as session:
            stmt = select(DomainModel).where(
                DomainModel.name == domain_name.lower(),
                DomainModel.is_hidden.is_(False),
            )
            if not self._allow_demo:
                stmt = stmt.where(DomainModel.is_demo.is_(False))
            row = (await session.execute(stmt)).scalar_one_or_none()
            if row is None:
                return None

            ind_map = await self._load_industries_for_domains(session, [row.id])
            feed_item = self._to_feed_item(row, ind_map)

            kw_rows = (
                (
                    await session.execute(
                        select(KeywordModel.keyword)
                        .where(KeywordModel.domain_id == row.id)
                        .order_by(KeywordModel.keyword.asc())
                    )
                )
                .scalars()
                .all()
            )

            # Similar available domains sharing an industry or TLD
            sim_stmt = select(DomainModel).where(
                DomainModel.id != row.id,
                DomainModel.is_hidden.is_(False),
                DomainModel.availability_status == "available",
            )
            if not self._allow_demo:
                sim_stmt = sim_stmt.where(DomainModel.is_demo.is_(False))
            if feed_item.industry_slugs:
                sim_subq = (
                    select(DomainIndustryModel.domain_id)
                    .join(IndustryModel, IndustryModel.id == DomainIndustryModel.industry_id)
                    .where(IndustryModel.slug.in_(feed_item.industry_slugs))
                )
                sim_stmt = sim_stmt.where(
                    or_(DomainModel.id.in_(sim_subq), DomainModel.tld == row.tld)
                )
            else:
                sim_stmt = sim_stmt.where(DomainModel.tld == row.tld)
            sim_stmt = sim_stmt.order_by(desc(DomainModel.score_total), asc(DomainModel.id)).limit(
                6
            )
            sim_rows = list((await session.execute(sim_stmt)).scalars().all())
            sim_ind_map = await self._load_industries_for_domains(session, [r.id for r in sim_rows])
            similar_items = tuple(self._to_feed_item(r, sim_ind_map) for r in sim_rows)

        score_result: DomainScoreResult | None = await self._score_repo.get_domain_score(row.id)
        price_comparison = await self._pricing_repo.get_domain_price_comparison(
            domain_name=row.name
        )
        return DomainDetail(
            domain=feed_item,
            summary=row.summary,
            pronunciation_guide=row.pronunciation_guide,
            use_cases=tuple(row.use_cases),
            keywords=tuple(str(k) for k in kw_rows),
            score=score_result,
            price_comparison=price_comparison,
            similar_domains=similar_items,
        )

    async def get_availability(self, domain_name: str) -> AvailabilitySnapshot | None:
        async with self._session_factory() as session:
            stmt = select(DomainModel).where(DomainModel.name == domain_name.lower())
            if not self._allow_demo:
                stmt = stmt.where(DomainModel.is_demo.is_(False))
            row = (await session.execute(stmt)).scalar_one_or_none()
            if row is None:
                return None
            return AvailabilitySnapshot(
                domain_name=row.name,
                status=cast(AvailabilityStatus, row.availability_status),
                source=row.availability_source or "unknown",
                checked_at=row.availability_checked_at,
                is_demo=row.is_demo,
            )

    async def search_catalog(
        self, query: str, *, tld: str | None = None, limit: int = 20
    ) -> list[DomainFeedItem]:
        async with self._session_factory() as session:
            q_clean = query.strip().lower()
            stmt = select(DomainModel).where(DomainModel.is_hidden.is_(False))
            if not self._allow_demo:
                stmt = stmt.where(DomainModel.is_demo.is_(False))
            if tld:
                norm_tld = tld.lower() if tld.startswith(".") else f".{tld.lower()}"
                stmt = stmt.where(DomainModel.tld == norm_tld)

            similarity_expr = func.similarity(DomainModel.name, q_clean)
            stmt = stmt.where(
                or_(
                    DomainModel.name.ilike(f"%{q_clean}%"),
                    DomainModel.sld.ilike(f"%{q_clean}%"),
                    similarity_expr > 0.2,
                )
            ).order_by(desc(similarity_expr), desc(DomainModel.score_total))
            stmt = stmt.limit(limit)

            rows: list[DomainModel] = list((await session.execute(stmt)).scalars().all())
            ind_map = await self._load_industries_for_domains(session, [r.id for r in rows])
            return [self._to_feed_item(r, ind_map) for r in rows]

    async def lookup_candidates_in_catalog(self, names: list[str]) -> dict[str, DomainFeedItem]:
        if not names:
            return {}
        async with self._session_factory() as session:
            stmt = select(DomainModel).where(
                DomainModel.name.in_([n.lower() for n in names]),
                DomainModel.is_hidden.is_(False),
            )
            if not self._allow_demo:
                stmt = stmt.where(DomainModel.is_demo.is_(False))
            rows: list[DomainModel] = list((await session.execute(stmt)).scalars().all())
            ind_map = await self._load_industries_for_domains(session, [r.id for r in rows])
            return {r.name: self._to_feed_item(r, ind_map) for r in rows}

    async def list_industries(self) -> list[IndustrySummary]:
        async with self._session_factory() as session:
            count_filter = [
                DomainModel.is_hidden.is_(False),
                DomainModel.availability_status == "available",
            ]
            if not self._allow_demo:
                count_filter.append(DomainModel.is_demo.is_(False))

            stmt = (
                select(
                    IndustryModel,
                    func.count(DomainModel.id).label("verified_count"),
                    func.max(DomainModel.availability_checked_at).label("last_checked"),
                )
                .outerjoin(
                    DomainIndustryModel,
                    DomainIndustryModel.industry_id == IndustryModel.id,
                )
                .outerjoin(
                    DomainModel,
                    and_(DomainModel.id == DomainIndustryModel.domain_id, *count_filter),
                )
                .where(IndustryModel.active.is_(True))
                .group_by(IndustryModel.id)
                .order_by(IndustryModel.sort_order.asc(), IndustryModel.name.asc())
            )
            rows = (await session.execute(stmt)).all()
            return [
                IndustrySummary(
                    slug=ind.slug,
                    name=ind.name,
                    description=ind.description,
                    verified_domain_count=int(cnt or 0),
                    min_index_domains=ind.min_index_domains,
                    last_verified_at=last_chk,
                )
                for ind, cnt, last_chk in rows
            ]

    async def get_industry_detail(self, slug: str) -> IndustryDetail | None:
        summaries = await self.list_industries()
        summary_by_slug = {s.slug: s for s in summaries}
        target_summary = summary_by_slug.get(slug.lower())
        if target_summary is None:
            return None

        async with self._session_factory() as session:
            ind_row = (
                await session.execute(
                    select(IndustryModel).where(IndustryModel.slug == slug.lower())
                )
            ).scalar_one_or_none()
            if ind_row is None:
                return None

            kw_rows = (
                (
                    await session.execute(
                        select(KeywordModel.keyword)
                        .where(KeywordModel.industry_id == ind_row.id)
                        .distinct()
                        .order_by(KeywordModel.keyword.asc())
                        .limit(12)
                    )
                )
                .scalars()
                .all()
            )

            base_filter = [
                DomainIndustryModel.industry_id == ind_row.id,
                DomainModel.is_hidden.is_(False),
                DomainModel.availability_status == "available",
            ]
            if not self._allow_demo:
                base_filter.append(DomainModel.is_demo.is_(False))

            async def _fetch_slice(
                order_clauses: list[Any], extra: list[Any] | None = None
            ) -> tuple[DomainFeedItem, ...]:
                q_stmt = (
                    select(DomainModel)
                    .join(DomainIndustryModel, DomainIndustryModel.domain_id == DomainModel.id)
                    .where(*base_filter, *(extra or []))
                    .order_by(*order_clauses)
                    .limit(8)
                )
                dom_rows = list((await session.execute(q_stmt)).scalars().all())
                imap = await self._load_industries_for_domains(session, [r.id for r in dom_rows])
                return tuple(self._to_feed_item(r, imap) for r in dom_rows)

            top_domains = await _fetch_slice([desc(DomainModel.score_total), asc(DomainModel.id)])
            newest_domains = await _fetch_slice(
                [desc(DomainModel.created_at), desc(DomainModel.id)]
            )
            short_domains = await _fetch_slice(
                [asc(DomainModel.length), desc(DomainModel.score_total)],
                [DomainModel.length <= 7],
            )
            affordable_domains = await _fetch_slice(
                [asc(DomainModel.best_reg_price_usd), desc(DomainModel.score_total)],
                [DomainModel.best_reg_price_usd.is_not(None)],
            )

            tld_rows = (
                (
                    await session.execute(
                        select(DomainModel.tld)
                        .join(DomainIndustryModel, DomainIndustryModel.domain_id == DomainModel.id)
                        .where(*base_filter)
                        .group_by(DomainModel.tld)
                        .order_by(desc(func.count(DomainModel.id)))
                        .limit(6)
                    )
                )
                .scalars()
                .all()
            )

            related = tuple(
                summary_by_slug[s] for s in ind_row.related_slugs if s in summary_by_slug
            )

            return IndustryDetail(
                industry=target_summary,
                top_keywords=tuple(str(k) for k in kw_rows),
                relevant_extensions=tuple(str(t) for t in tld_rows),
                related_industries=related,
                top_domains=top_domains,
                newest_domains=newest_domains,
                short_domains=short_domains,
                affordable_domains=affordable_domains,
            )

    async def get_stats(self) -> CatalogStats:
        async with self._session_factory() as session:
            dom_filter = [
                DomainModel.is_hidden.is_(False),
                DomainModel.availability_status == "available",
            ]
            if not self._allow_demo:
                dom_filter.append(DomainModel.is_demo.is_(False))

            row = (
                await session.execute(
                    select(
                        func.count(DomainModel.id),
                        func.max(DomainModel.availability_checked_at),
                    ).where(*dom_filter)
                )
            ).one()
            avail_count = int(row[0] or 0)
            last_updated = row[1]

            ind_count = int(
                (
                    await session.execute(
                        select(func.count(IndustryModel.id)).where(IndustryModel.active.is_(True))
                    )
                ).scalar_one()
                or 0
            )
            registrars = await self._pricing_repo.list_registrars()

            return CatalogStats(
                available_domains=avail_count,
                industries_covered=ind_count,
                registrars_compared=len(registrars),
                last_updated_at=last_updated,
                is_demo=self._allow_demo,
            )
