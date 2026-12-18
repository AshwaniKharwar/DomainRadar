"""FastAPI router for registrars and extension pricing comparison."""

from __future__ import annotations

from datetime import datetime
from typing import cast

from fastapi import APIRouter, Query, Request
from pydantic import BaseModel

from app.modules.pricing.core.calculator import (
    PriceComparisonResult,
    PricingService,
    RegistrarQuote,
)

router = APIRouter(prefix="/api/v1", tags=["pricing"])


class RegistrarSchema(BaseModel):
    slug: str
    name: str
    website_url: str
    pricing_source_label: str
    supported_tlds: list[str]
    verified_features: list[str]
    is_demo: bool
    active: bool


class RegistrarQuoteSchema(BaseModel):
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


class PriceComparisonSchema(BaseModel):
    target: str
    currency: str
    quotes: list[RegistrarQuoteSchema]
    cheapest_reg_slug: str | None
    cheapest_renew_slug: str | None
    best_three_year_slug: str | None


def quote_to_schema(q: RegistrarQuote) -> RegistrarQuoteSchema:
    return RegistrarQuoteSchema(
        registrar_slug=q.registrar_slug,
        registrar_name=q.registrar_name,
        tld=q.tld,
        registration_price=float(q.registration_price)
        if q.registration_price is not None
        else None,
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


def comparison_to_schema(res: PriceComparisonResult) -> PriceComparisonSchema:
    return PriceComparisonSchema(
        target=res.target,
        currency=res.currency,
        quotes=[quote_to_schema(q) for q in res.quotes],
        cheapest_reg_slug=res.cheapest_reg_slug,
        cheapest_renew_slug=res.cheapest_renew_slug,
        best_three_year_slug=res.best_three_year_slug,
    )


def _get_pricing_service(request: Request) -> PricingService:
    return cast(PricingService, request.app.state.container.pricing_service)


@router.get("/registrars", response_model=list[RegistrarSchema])
async def list_registrars(request: Request) -> list[RegistrarSchema]:
    service = _get_pricing_service(request)
    items = await service.list_registrars()
    return [
        RegistrarSchema(
            slug=r.slug,
            name=r.name,
            website_url=r.website_url,
            pricing_source_label=r.pricing_source_label,
            supported_tlds=list(r.supported_tlds),
            verified_features=list(r.verified_features),
            is_demo=r.is_demo,
            active=r.active,
        )
        for r in items
    ]


@router.get("/prices/extensions", response_model=list[PriceComparisonSchema])
async def list_extension_prices(
    request: Request,
    tld: str | None = Query(default=None, max_length=32),
) -> list[PriceComparisonSchema]:
    service = _get_pricing_service(request)
    results = await service.compare_extensions(tld=tld)
    return [comparison_to_schema(r) for r in results]
