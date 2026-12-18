"""Public API for the domains module (pure core DTOs, ports, and services only)."""

from app.modules.domains.core.models import (
    AvailabilitySnapshot,
    AvailabilityStatus,
    CatalogStats,
    DomainDetail,
    DomainFeedItem,
    FeedFilters,
    FeedPage,
    FeedSort,
    FeedTab,
    IndustryDetail,
    IndustrySummary,
    SearchCandidate,
    SearchResult,
)
from app.modules.domains.core.search import (
    classify_search_input,
    decode_cursor,
    encode_cursor,
    generate_domain_candidates,
    normalize_domain_input,
)
from app.modules.domains.core.service import DemoSearchPort, DomainRepository, DomainService

__all__ = [
    "AvailabilitySnapshot",
    "AvailabilityStatus",
    "CatalogStats",
    "DemoSearchPort",
    "DomainDetail",
    "DomainFeedItem",
    "DomainRepository",
    "DomainService",
    "FeedFilters",
    "FeedPage",
    "FeedSort",
    "FeedTab",
    "IndustryDetail",
    "IndustrySummary",
    "SearchCandidate",
    "SearchResult",
    "classify_search_input",
    "decode_cursor",
    "encode_cursor",
    "generate_domain_candidates",
    "normalize_domain_input",
]
