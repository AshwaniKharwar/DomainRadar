"""FastAPI router for domain discovery, search, details, industries, and stats."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import cast

from fastapi import APIRouter, Query, Request
from pydantic import BaseModel

from app.modules.domains.core.models import (
    AvailabilityStatus,
    DomainDetail,
    DomainFeedItem,
    FeedFilters,
    FeedSort,
    FeedTab,
    IndustrySummary,
    PricingTier,
    SearchClassification,
    WordCountFilter,
)
from app.modules.domains.core.service import DomainService
from app.modules.pricing import PriceComparisonResult, PricingService, RegistrarQuote
from app.shared import DomainNotFoundError, ValidationError

router = APIRouter(prefix="/api/v1", tags=["domains"])


class DomainRegistrarQuoteSchema(BaseModel):
    registrar_slug: str
    registrar_name: str
    tld: str
    registration_price: float | None
    renewal_price: float | None
    transfer_price: float | None
    three_year_cost: float | None
    currency: str
    min_years: int
    is_premium: bool
    is_promo: bool
    promo_note: str | None
    features: list[str]
    source: str
    updated_at: datetime
    is_demo: bool


class DomainPriceComparisonSchema(BaseModel):
    target: str
    currency: str
    quotes: list[DomainRegistrarQuoteSchema]
    cheapest_reg_slug: str | None
    cheapest_renew_slug: str | None
    best_three_year_slug: str | None


def _quote_to_schema(q: RegistrarQuote) -> DomainRegistrarQuoteSchema:
    return DomainRegistrarQuoteSchema(
        registrar_slug=q.registrar_slug,
        registrar_name=q.registrar_name,
        tld=q.tld,
        registration_price=(
            float(q.registration_price) if q.registration_price is not None else None
        ),
        renewal_price=float(q.renewal_price) if q.renewal_price is not None else None,
        transfer_price=float(q.transfer_price) if q.transfer_price is not None else None,
        three_year_cost=float(q.three_year_cost) if q.three_year_cost is not None else None,
        currency=q.currency,
        min_years=q.min_years,
        is_premium=q.is_premium,
        is_promo=q.is_promo,
        promo_note=q.promo_note,
        features=list(q.features),
        source=q.source,
        updated_at=q.updated_at,
        is_demo=q.is_demo,
    )


def _comparison_to_schema(res: PriceComparisonResult) -> DomainPriceComparisonSchema:
    return DomainPriceComparisonSchema(
        target=res.target,
        currency=res.currency,
        quotes=[_quote_to_schema(q) for q in res.quotes],
        cheapest_reg_slug=res.cheapest_reg_slug,
        cheapest_renew_slug=res.cheapest_renew_slug,
        best_three_year_slug=res.best_three_year_slug,
    )


class DomainFeedItemSchema(BaseModel):
    id: int
    name: str
    sld: str
    tld: str
    length: int
    word_count: int
    has_numbers: bool
    has_hyphens: bool
    industries: list[str]
    industry_slugs: list[str]
    score_total: int | None
    score_label: str | None
    availability_status: AvailabilityStatus
    availability_checked_at: datetime | None
    availability_source: str | None
    best_reg_price_usd: float | None
    best_renew_price_usd: float | None
    best_three_year_cost_usd: float | None
    cheapest_registrar_slug: str | None
    cheapest_registrar_name: str | None
    is_premium: bool
    is_featured: bool
    is_demo: bool
    created_at: datetime


class FeedPageSchema(BaseModel):
    items: list[DomainFeedItemSchema]
    next_cursor: str | None
    has_more: bool
    limit: int


class FactorScoreSchema(BaseModel):
    key: str
    label: str
    raw_score: int | None
    base_weight: int
    effective_weight: float
    weighted_contribution: float
    method: str


class DomainScoreSchema(BaseModel):
    total: int
    label: str
    weights_version: str
    model: str
    prompt_version: str
    trend_active: bool
    factors: list[FactorScoreSchema]


class DomainDetailSchema(BaseModel):
    domain: DomainFeedItemSchema
    summary: str | None
    pronunciation_guide: str | None
    use_cases: list[str]
    keywords: list[str]
    score: DomainScoreSchema | None
    price_comparison: DomainPriceComparisonSchema | None
    similar_domains: list[DomainFeedItemSchema]


class AvailabilitySnapshotSchema(BaseModel):
    domain_name: str
    status: AvailabilityStatus
    source: str
    checked_at: datetime | None
    is_demo: bool


class SearchCandidateSchema(BaseModel):
    name: str
    sld: str
    tld: str
    status: AvailabilityStatus
    source: str
    checked_at: datetime | None
    in_catalog: bool
    score_total: int | None
    best_reg_price_usd: float | None
    cheapest_registrar_name: str | None
    is_demo: bool


class SearchResultSchema(BaseModel):
    query: str
    normalized_query: str
    classification: SearchClassification
    exact_matches: list[SearchCandidateSchema]
    variations: list[SearchCandidateSchema]
    catalog_matches: list[DomainFeedItemSchema]


class IndustrySummarySchema(BaseModel):
    slug: str
    name: str
    description: str
    verified_domain_count: int
    min_index_domains: int
    last_verified_at: datetime | None


class IndustryDetailSchema(BaseModel):
    industry: IndustrySummarySchema
    top_keywords: list[str]
    relevant_extensions: list[str]
    related_industries: list[IndustrySummarySchema]
    top_domains: list[DomainFeedItemSchema]
    newest_domains: list[DomainFeedItemSchema]
    short_domains: list[DomainFeedItemSchema]
    affordable_domains: list[DomainFeedItemSchema]


class CatalogStatsSchema(BaseModel):
    available_domains: int
    industries_covered: int
    registrars_compared: int
    last_updated_at: datetime | None
    is_demo: bool


def _feed_item_to_schema(item: DomainFeedItem) -> DomainFeedItemSchema:
    return DomainFeedItemSchema(
        id=item.id,
        name=item.name,
        sld=item.sld,
        tld=item.tld,
        length=item.length,
        word_count=item.word_count,
        has_numbers=item.has_numbers,
        has_hyphens=item.has_hyphens,
        industries=list(item.industries),
        industry_slugs=list(item.industry_slugs),
        score_total=item.score_total,
        score_label=item.score_label,
        availability_status=item.availability_status,
        availability_checked_at=item.availability_checked_at,
        availability_source=item.availability_source,
        best_reg_price_usd=(
            float(item.best_reg_price_usd) if item.best_reg_price_usd is not None else None
        ),
        best_renew_price_usd=(
            float(item.best_renew_price_usd) if item.best_renew_price_usd is not None else None
        ),
        best_three_year_cost_usd=(
            float(item.best_three_year_cost_usd)
            if item.best_three_year_cost_usd is not None
            else None
        ),
        cheapest_registrar_slug=item.cheapest_registrar_slug,
        cheapest_registrar_name=item.cheapest_registrar_name,
        is_premium=item.is_premium,
        is_featured=item.is_featured,
        is_demo=item.is_demo,
        created_at=item.created_at,
    )


def _industry_to_schema(ind: IndustrySummary) -> IndustrySummarySchema:
    return IndustrySummarySchema(
        slug=ind.slug,
        name=ind.name,
        description=ind.description,
        verified_domain_count=ind.verified_domain_count,
        min_index_domains=ind.min_index_domains,
        last_verified_at=ind.last_verified_at,
    )


def _detail_to_schema(detail: DomainDetail) -> DomainDetailSchema:
    score_schema: DomainScoreSchema | None = None
    if detail.score is not None:
        score_schema = DomainScoreSchema(
            total=detail.score.total,
            label=detail.score.label,
            weights_version=detail.score.weights_version,
            model=detail.score.model,
            prompt_version=detail.score.prompt_version,
            trend_active=detail.score.trend_active,
            factors=[
                FactorScoreSchema(
                    key=f.key,
                    label=f.label,
                    raw_score=f.raw_score,
                    base_weight=f.base_weight,
                    effective_weight=f.effective_weight,
                    weighted_contribution=f.weighted_contribution,
                    method=f.method,
                )
                for f in detail.score.factors
            ],
        )

    return DomainDetailSchema(
        domain=_feed_item_to_schema(detail.domain),
        summary=detail.summary,
        pronunciation_guide=detail.pronunciation_guide,
        use_cases=list(detail.use_cases),
        keywords=list(detail.keywords),
        score=score_schema,
        price_comparison=(
            _comparison_to_schema(detail.price_comparison)
            if detail.price_comparison is not None
            else None
        ),
        similar_domains=[_feed_item_to_schema(s) for s in detail.similar_domains],
    )


def _get_domain_service(request: Request) -> DomainService:
    return cast(DomainService, request.app.state.container.domain_service)


def _get_pricing_service(request: Request) -> PricingService:
    return cast(PricingService, request.app.state.container.pricing_service)


@router.get("/domains", response_model=FeedPageSchema)
async def list_domains(
    request: Request,
    tab: FeedTab = Query(default="todays_picks"),
    q: str | None = Query(default=None, max_length=128),
    industry: str | None = Query(default=None, max_length=64),
    tld: str | None = Query(default=None, max_length=32),
    reg_min: Decimal | None = Query(default=None, ge=0),
    reg_max: Decimal | None = Query(default=None, ge=0),
    renew_min: Decimal | None = Query(default=None, ge=0),
    renew_max: Decimal | None = Query(default=None, ge=0),
    length_min: int | None = Query(default=None, ge=1, le=63),
    length_max: int | None = Query(default=None, ge=1, le=63),
    min_score: int | None = Query(default=None, ge=0, le=100),
    word_count: WordCountFilter = Query(default="any"),
    exclude_numbers: bool = Query(default=False),
    exclude_hyphens: bool = Query(default=False),
    pricing_tier: PricingTier = Query(default="standard"),
    registrar: str | None = Query(default=None, max_length=64),
    recently_verified_hours: int | None = Query(default=None, ge=1, le=720),
    available_only: bool = Query(default=True),
    sort: FeedSort = Query(default="score_desc"),
    limit: int = Query(default=25, ge=25, le=100),
    cursor: str | None = Query(default=None, max_length=256),
) -> FeedPageSchema:
    if limit not in (25, 50, 100):
        raise ValidationError("limit must be one of 25, 50, or 100.")
    service = _get_domain_service(request)
    page = await service.list_feed(
        FeedFilters(
            tab=tab,
            q=q,
            industry=industry,
            tld=tld,
            reg_min=reg_min,
            reg_max=reg_max,
            renew_min=renew_min,
            renew_max=renew_max,
            length_min=length_min,
            length_max=length_max,
            min_score=min_score,
            word_count=word_count,
            exclude_numbers=exclude_numbers,
            exclude_hyphens=exclude_hyphens,
            pricing_tier=pricing_tier,
            registrar=registrar,
            recently_verified_hours=recently_verified_hours,
            available_only=available_only,
            sort=sort,
            limit=limit,
            cursor=cursor,
        )
    )
    return FeedPageSchema(
        items=[_feed_item_to_schema(i) for i in page.items],
        next_cursor=page.next_cursor,
        has_more=page.has_more,
        limit=page.limit,
    )


@router.get("/domains/{name}", response_model=DomainDetailSchema)
async def get_domain_detail(request: Request, name: str) -> DomainDetailSchema:
    service = _get_domain_service(request)
    detail = await service.get_domain_detail(name)
    return _detail_to_schema(detail)


@router.get("/domains/{name}/availability", response_model=AvailabilitySnapshotSchema)
async def get_domain_availability(request: Request, name: str) -> AvailabilitySnapshotSchema:
    service = _get_domain_service(request)
    snap = await service.get_availability(name)
    return AvailabilitySnapshotSchema(
        domain_name=snap.domain_name,
        status=snap.status,
        source=snap.source,
        checked_at=snap.checked_at,
        is_demo=snap.is_demo,
    )


@router.get("/domains/{name}/prices", response_model=DomainPriceComparisonSchema)
async def get_domain_prices(request: Request, name: str) -> DomainPriceComparisonSchema:
    pricing_service = _get_pricing_service(request)
    result = await pricing_service.compare_domain(domain_name=name)
    if result is None:
        raise DomainNotFoundError(f"Domain '{name}' was not found in the catalog.")
    return _comparison_to_schema(result)


@router.get("/search", response_model=SearchResultSchema)
async def search_domains(
    request: Request,
    q: str = Query(..., min_length=1, max_length=200),
    tld: str | None = Query(default=None, max_length=32),
) -> SearchResultSchema:
    service = _get_domain_service(request)
    res = await service.search(q, tld=tld)
    return SearchResultSchema(
        query=res.query,
        normalized_query=res.normalized_query,
        classification=res.classification,
        exact_matches=[
            SearchCandidateSchema(
                name=c.name,
                sld=c.sld,
                tld=c.tld,
                status=c.status,
                source=c.source,
                checked_at=c.checked_at,
                in_catalog=c.in_catalog,
                score_total=c.score_total,
                best_reg_price_usd=(
                    float(c.best_reg_price_usd) if c.best_reg_price_usd is not None else None
                ),
                cheapest_registrar_name=c.cheapest_registrar_name,
                is_demo=c.is_demo,
            )
            for c in res.exact_matches
        ],
        variations=[
            SearchCandidateSchema(
                name=c.name,
                sld=c.sld,
                tld=c.tld,
                status=c.status,
                source=c.source,
                checked_at=c.checked_at,
                in_catalog=c.in_catalog,
                score_total=c.score_total,
                best_reg_price_usd=(
                    float(c.best_reg_price_usd) if c.best_reg_price_usd is not None else None
                ),
                cheapest_registrar_name=c.cheapest_registrar_name,
                is_demo=c.is_demo,
            )
            for c in res.variations
        ],
        catalog_matches=[_feed_item_to_schema(m) for m in res.catalog_matches],
    )


@router.get("/industries", response_model=list[IndustrySummarySchema])
async def list_industries(request: Request) -> list[IndustrySummarySchema]:
    service = _get_domain_service(request)
    items = await service.list_industries()
    return [_industry_to_schema(i) for i in items]


@router.get("/industries/{slug}", response_model=IndustryDetailSchema)
async def get_industry_detail(request: Request, slug: str) -> IndustryDetailSchema:
    service = _get_domain_service(request)
    detail = await service.get_industry_detail(slug)
    return IndustryDetailSchema(
        industry=_industry_to_schema(detail.industry),
        top_keywords=list(detail.top_keywords),
        relevant_extensions=list(detail.relevant_extensions),
        related_industries=[_industry_to_schema(r) for r in detail.related_industries],
        top_domains=[_feed_item_to_schema(d) for d in detail.top_domains],
        newest_domains=[_feed_item_to_schema(d) for d in detail.newest_domains],
        short_domains=[_feed_item_to_schema(d) for d in detail.short_domains],
        affordable_domains=[_feed_item_to_schema(d) for d in detail.affordable_domains],
    )


@router.get("/stats", response_model=CatalogStatsSchema)
async def get_catalog_stats(request: Request) -> CatalogStatsSchema:
    service = _get_domain_service(request)
    stats = await service.get_stats()
    return CatalogStatsSchema(
        available_domains=stats.available_domains,
        industries_covered=stats.industries_covered,
        registrars_compared=stats.registrars_compared,
        last_updated_at=stats.last_updated_at,
        is_demo=stats.is_demo,
    )
