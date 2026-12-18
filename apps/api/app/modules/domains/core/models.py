"""Pure Python domain discovery DTOs and query filters."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Literal

from app.modules.pricing import PriceComparisonResult
from app.modules.scoring import DomainScoreResult

AvailabilityStatus = Literal["available", "taken", "premium", "unknown", "unverified"]
FeedTab = Literal["todays_picks", "top_rated", "recently_added", "short", "budget"]
FeedSort = Literal[
    "score_desc",
    "reg_price_asc",
    "renew_price_asc",
    "three_year_asc",
    "length_asc",
    "recent_desc",
]
PricingTier = Literal["standard", "premium", "all"]
WordCountFilter = Literal["any", "1", "2"]
SearchClassification = Literal["full_domain", "keyword", "idea"]


@dataclass(frozen=True, slots=True)
class IndustrySummary:
    slug: str
    name: str
    description: str
    verified_domain_count: int
    min_index_domains: int
    last_verified_at: datetime | None


@dataclass(frozen=True, slots=True)
class DomainFeedItem:
    id: int
    name: str
    sld: str
    tld: str
    length: int
    word_count: int
    has_numbers: bool
    has_hyphens: bool
    industries: tuple[str, ...]
    industry_slugs: tuple[str, ...]
    score_total: int | None
    score_label: str | None
    availability_status: AvailabilityStatus
    availability_checked_at: datetime | None
    availability_source: str | None
    best_reg_price_usd: Decimal | None
    best_renew_price_usd: Decimal | None
    best_three_year_cost_usd: Decimal | None
    cheapest_registrar_slug: str | None
    cheapest_registrar_name: str | None
    is_premium: bool
    is_featured: bool
    is_demo: bool
    created_at: datetime


@dataclass(frozen=True, slots=True)
class IndustryDetail:
    industry: IndustrySummary
    top_keywords: tuple[str, ...]
    relevant_extensions: tuple[str, ...]
    related_industries: tuple[IndustrySummary, ...]
    top_domains: tuple[DomainFeedItem, ...]
    newest_domains: tuple[DomainFeedItem, ...]
    short_domains: tuple[DomainFeedItem, ...]
    affordable_domains: tuple[DomainFeedItem, ...]


@dataclass(frozen=True, slots=True)
class FeedFilters:
    tab: FeedTab = "todays_picks"
    q: str | None = None
    industry: str | None = None
    tld: str | None = None
    reg_min: Decimal | None = None
    reg_max: Decimal | None = None
    renew_min: Decimal | None = None
    renew_max: Decimal | None = None
    length_min: int | None = None
    length_max: int | None = None
    min_score: int | None = None
    word_count: WordCountFilter = "any"
    exclude_numbers: bool = False
    exclude_hyphens: bool = False
    pricing_tier: PricingTier = "standard"
    registrar: str | None = None
    recently_verified_hours: int | None = None
    available_only: bool = True
    sort: FeedSort = "score_desc"
    limit: int = 25
    cursor: str | None = None


@dataclass(frozen=True, slots=True)
class FeedPage:
    items: tuple[DomainFeedItem, ...]
    next_cursor: str | None
    has_more: bool
    limit: int


@dataclass(frozen=True, slots=True)
class AvailabilitySnapshot:
    domain_name: str
    status: AvailabilityStatus
    source: str
    checked_at: datetime | None
    is_demo: bool


@dataclass(frozen=True, slots=True)
class DomainDetail:
    domain: DomainFeedItem
    summary: str | None
    pronunciation_guide: str | None
    use_cases: tuple[str, ...]
    keywords: tuple[str, ...]
    score: DomainScoreResult | None
    price_comparison: PriceComparisonResult | None
    similar_domains: tuple[DomainFeedItem, ...]


@dataclass(frozen=True, slots=True)
class SearchCandidate:
    name: str
    sld: str
    tld: str
    status: AvailabilityStatus
    source: str
    checked_at: datetime | None
    in_catalog: bool
    score_total: int | None
    best_reg_price_usd: Decimal | None
    cheapest_registrar_name: str | None
    is_demo: bool


@dataclass(frozen=True, slots=True)
class SearchResult:
    query: str
    normalized_query: str
    classification: SearchClassification
    exact_matches: tuple[SearchCandidate, ...]
    variations: tuple[SearchCandidate, ...]
    catalog_matches: tuple[DomainFeedItem, ...]


@dataclass(frozen=True, slots=True)
class CatalogStats:
    available_domains: int
    industries_covered: int
    registrars_compared: int
    last_updated_at: datetime | None
    is_demo: bool
