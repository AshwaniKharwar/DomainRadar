"""Domains & industries application services (pure Python, port-driven)."""

from __future__ import annotations

from typing import Protocol

from app.modules.domains.core.models import (
    AvailabilitySnapshot,
    CatalogStats,
    DomainDetail,
    DomainFeedItem,
    FeedFilters,
    FeedPage,
    IndustryDetail,
    IndustrySummary,
    SearchCandidate,
    SearchResult,
)
from app.modules.domains.core.search import (
    classify_search_input,
    generate_domain_candidates,
)
from app.shared import DomainNotFoundError


class DomainRepository(Protocol):
    """Port for querying persisted domains, industries, and catalog stats."""

    async def list_feed(self, filters: FeedFilters) -> FeedPage: ...

    async def get_domain_detail(self, domain_name: str) -> DomainDetail | None: ...

    async def get_availability(self, domain_name: str) -> AvailabilitySnapshot | None: ...

    async def search_catalog(
        self, query: str, *, tld: str | None = None, limit: int = 20
    ) -> list[DomainFeedItem]: ...

    async def lookup_candidates_in_catalog(self, names: list[str]) -> dict[str, DomainFeedItem]: ...

    async def list_industries(self) -> list[IndustrySummary]: ...

    async def get_industry_detail(self, slug: str) -> IndustryDetail | None: ...

    async def get_stats(self) -> CatalogStats: ...


class DemoSearchPort(Protocol):
    """Port for generating deterministic demo availability results for uncataloged queries."""

    def check_candidates(self, names: list[str]) -> list[SearchCandidate]: ...


class DomainService:
    """Facade use-case service for domain discovery, search, industries, and details."""

    def __init__(
        self,
        repo: DomainRepository,
        demo_search: DemoSearchPort | None = None,
    ) -> None:
        self._repo = repo
        self._demo_search = demo_search

    async def list_feed(self, filters: FeedFilters) -> FeedPage:
        return await self._repo.list_feed(filters)

    async def get_domain_detail(self, domain_name: str) -> DomainDetail:
        detail = await self._repo.get_domain_detail(domain_name.strip().lower())
        if detail is None:
            raise DomainNotFoundError(f"Domain '{domain_name}' was not found in the catalog.")
        return detail

    async def get_availability(self, domain_name: str) -> AvailabilitySnapshot:
        snap = await self._repo.get_availability(domain_name.strip().lower())
        if snap is None:
            raise DomainNotFoundError(f"Domain '{domain_name}' was not found in the catalog.")
        return snap

    async def list_industries(self) -> list[IndustrySummary]:
        return await self._repo.list_industries()

    async def get_industry_detail(self, slug: str) -> IndustryDetail:
        detail = await self._repo.get_industry_detail(slug.strip().lower())
        if detail is None:
            raise DomainNotFoundError(f"Industry '{slug}' was not found.")
        return detail

    async def get_stats(self) -> CatalogStats:
        return await self._repo.get_stats()

    async def search(self, query: str, *, tld: str | None = None) -> SearchResult:
        classification, normalized = classify_search_input(query)
        exact_names, variation_names = generate_domain_candidates(
            classification, normalized, preferred_tld=tld
        )
        all_names = exact_names + variation_names
        catalog_map = await self._repo.lookup_candidates_in_catalog(all_names)
        catalog_matches = await self._repo.search_catalog(normalized, tld=tld, limit=20)

        def _build_candidates(names: list[str]) -> list[SearchCandidate]:
            out: list[SearchCandidate] = []
            missing: list[str] = []
            for name in names:
                item = catalog_map.get(name)
                if item is not None:
                    out.append(
                        SearchCandidate(
                            name=item.name,
                            sld=item.sld,
                            tld=item.tld,
                            status=item.availability_status,
                            source=item.availability_source or "catalog",
                            checked_at=item.availability_checked_at,
                            in_catalog=True,
                            score_total=item.score_total,
                            best_reg_price_usd=item.best_reg_price_usd,
                            cheapest_registrar_name=item.cheapest_registrar_name,
                            is_demo=item.is_demo,
                        )
                    )
                else:
                    missing.append(name)

            if missing:
                if self._demo_search is not None:
                    out.extend(self._demo_search.check_candidates(missing))
                else:
                    for name in missing:
                        sld, _, ext = name.partition(".")
                        out.append(
                            SearchCandidate(
                                name=name,
                                sld=sld,
                                tld=f".{ext}" if ext else "",
                                status="unverified",
                                source="unverified",
                                checked_at=None,
                                in_catalog=False,
                                score_total=None,
                                best_reg_price_usd=None,
                                cheapest_registrar_name=None,
                                is_demo=False,
                            )
                        )
            return out

        return SearchResult(
            query=query,
            normalized_query=normalized,
            classification=classification,
            exact_matches=tuple(_build_candidates(exact_names)),
            variations=tuple(_build_candidates(variation_names)),
            catalog_matches=tuple(catalog_matches),
        )
