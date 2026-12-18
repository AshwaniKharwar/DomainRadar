"""Affiliate-neutral registrar pricing math and comparison service."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Protocol


@dataclass(frozen=True, slots=True)
class RegistrarSummary:
    """Public registrar metadata and supported capabilities."""

    slug: str
    name: str
    website_url: str
    pricing_source_label: str
    supported_tlds: tuple[str, ...]
    verified_features: tuple[str, ...]
    is_demo: bool
    active: bool


@dataclass(frozen=True, slots=True)
class RegistrarQuote:
    """Normalized per-registrar quote for a domain or TLD."""

    registrar_slug: str
    registrar_name: str
    tld: str
    registration_price: Decimal | None
    renewal_price: Decimal | None
    transfer_price: Decimal | None
    three_year_cost: Decimal | None
    currency: str
    min_years: int
    is_premium: bool
    is_promo: bool
    promo_note: str | None
    features: tuple[str, ...]
    source: str
    updated_at: datetime
    is_demo: bool


@dataclass(frozen=True, slots=True)
class PriceComparisonResult:
    """Affiliate-neutral registrar comparison for a domain or TLD."""

    target: str
    currency: str
    quotes: tuple[RegistrarQuote, ...]
    cheapest_reg_slug: str | None
    cheapest_renew_slug: str | None
    best_three_year_slug: str | None


def compute_three_year_cost(
    reg_price: Decimal | None,
    renew_price: Decimal | None,
    *,
    min_years: int = 1,
) -> Decimal | None:
    """Compute estimated 3-year total cost accounting for multi-year TLD minimums."""
    if reg_price is None:
        return None
    effective_renew = renew_price if renew_price is not None else reg_price
    if min_years >= 3:
        return (reg_price * Decimal(3)).quantize(Decimal("0.01"))
    if min_years == 2:
        return (reg_price * Decimal(2) + effective_renew).quantize(Decimal("0.01"))
    return (reg_price + effective_renew * Decimal(2)).quantize(Decimal("0.01"))


def _pick_lowest_slug(
    quotes: tuple[RegistrarQuote, ...],
    extractor: str,
) -> str | None:
    candidates: list[tuple[Decimal, str]] = []
    for quote in quotes:
        val = getattr(quote, extractor)
        if val is not None:
            candidates.append((val, quote.registrar_slug))
    if not candidates:
        return None
    candidates.sort(key=lambda pair: (pair[0], pair[1]))
    return candidates[0][1]


def build_price_comparison(
    target: str,
    quotes: list[RegistrarQuote],
    *,
    currency: str = "USD",
) -> PriceComparisonResult:
    """Sort quotes purely by 3-year cost then registration price (never by commission)."""
    sorted_quotes = tuple(
        sorted(
            quotes,
            key=lambda q: (
                q.three_year_cost if q.three_year_cost is not None else Decimal("999999"),
                q.registration_price if q.registration_price is not None else Decimal("999999"),
                q.registrar_slug,
            ),
        )
    )
    return PriceComparisonResult(
        target=target,
        currency=currency,
        quotes=sorted_quotes,
        cheapest_reg_slug=_pick_lowest_slug(sorted_quotes, "registration_price"),
        cheapest_renew_slug=_pick_lowest_slug(sorted_quotes, "renewal_price"),
        best_three_year_slug=_pick_lowest_slug(sorted_quotes, "three_year_cost"),
    )


class PricingRepository(Protocol):
    """Port for querying registrars and standard/domain-specific prices."""

    async def list_registrars(self) -> list[RegistrarSummary]: ...

    async def list_extension_comparison(
        self, *, tld: str | None = None
    ) -> list[PriceComparisonResult]: ...

    async def get_domain_price_comparison(
        self, *, domain_name: str
    ) -> PriceComparisonResult | None: ...


class PricingService:
    """Use-case service for registrar metadata and neutral price comparison."""

    def __init__(self, repo: PricingRepository) -> None:
        self._repo = repo

    async def list_registrars(self) -> list[RegistrarSummary]:
        return await self._repo.list_registrars()

    async def compare_extensions(self, *, tld: str | None = None) -> list[PriceComparisonResult]:
        return await self._repo.list_extension_comparison(tld=tld)

    async def compare_domain(self, *, domain_name: str) -> PriceComparisonResult | None:
        return await self._repo.get_domain_price_comparison(domain_name=domain_name.lower())
