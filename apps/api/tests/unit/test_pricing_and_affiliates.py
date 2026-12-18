"""Unit tests for 3-year cost math, affiliate-neutral comparison, and link builder."""

from datetime import UTC, datetime
from decimal import Decimal

from app.modules.affiliates import AffiliateTemplateConfig, build_affiliate_url
from app.modules.pricing import (
    RegistrarQuote,
    build_price_comparison,
    compute_three_year_cost,
)


def test_three_year_cost_handles_standard_and_two_year_minimums() -> None:
    assert compute_three_year_cost(Decimal("10.00"), Decimal("15.00"), min_years=1) == Decimal(
        "40.00"
    )
    assert compute_three_year_cost(Decimal("68.00"), Decimal("70.00"), min_years=2) == Decimal(
        "206.00"
    )


def test_price_comparison_highlights_cheapest_independently() -> None:
    now = datetime.now(UTC)
    q1 = RegistrarQuote(
        registrar_slug="promo-reg",
        registrar_name="PromoReg",
        tld=".tech",
        registration_price=Decimal("3.99"),
        renewal_price=Decimal("44.00"),
        transfer_price=Decimal("40.00"),
        three_year_cost=compute_three_year_cost(Decimal("3.99"), Decimal("44.00")),
        currency="USD",
        min_years=1,
        is_premium=False,
        is_promo=True,
        promo_note="Renews higher",
        features=("DNSSEC",),
        source="demo",
        updated_at=now,
        is_demo=True,
    )
    q2 = RegistrarQuote(
        registrar_slug="steady-reg",
        registrar_name="SteadyReg",
        tld=".tech",
        registration_price=Decimal("6.99"),
        renewal_price=Decimal("30.00"),
        transfer_price=Decimal("30.00"),
        three_year_cost=compute_three_year_cost(Decimal("6.99"), Decimal("30.00")),
        currency="USD",
        min_years=1,
        is_premium=False,
        is_promo=False,
        promo_note=None,
        features=("WHOIS privacy",),
        source="demo",
        updated_at=now,
        is_demo=True,
    )
    comp = build_price_comparison(".tech", [q1, q2])
    assert comp.cheapest_reg_slug == "promo-reg"
    assert comp.cheapest_renew_slug == "steady-reg"
    assert comp.best_three_year_slug == "steady-reg"
    assert comp.quotes[0].registrar_slug == "steady-reg"


def test_affiliate_builder_blocks_unlisted_hosts_and_invalid_domains() -> None:
    cfg = AffiliateTemplateConfig(
        registrar_slug="example",
        network="direct",
        affiliate_id="aff-1",
        url_template="https://example-registrar.com/buy?domain={domain}&aff={affiliate_id}",
        allowed_hosts=("example-registrar.com",),
        tracking_params={"utm_source": "domainradar"},
        active=True,
    )
    assert (
        build_affiliate_url(cfg, "Kestrel.AI")
        == "https://example-registrar.com/buy?domain=kestrel.ai&aff=aff-1&utm_source=domainradar"
    )
    assert build_affiliate_url(cfg, "https://evil.com/phish") is None
    assert build_affiliate_url(cfg, "bad domain!") is None

    evil_cfg = AffiliateTemplateConfig(
        registrar_slug="bad",
        network="direct",
        affiliate_id="aff-1",
        url_template="https://evil-redirect.com/?d={domain}",
        allowed_hosts=("example-registrar.com",),
        tracking_params={},
        active=True,
    )
    assert build_affiliate_url(evil_cfg, "kestrel.ai") is None
