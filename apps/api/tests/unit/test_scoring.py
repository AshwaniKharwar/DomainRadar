"""Unit tests for deterministic scoring math and weight renormalization."""

from decimal import Decimal

from app.modules.scoring import (
    ScoringFactorsInput,
    compute_domain_score,
    compute_length_score,
    compute_pronounceability_score,
    score_label,
)


def test_score_labels_match_thresholds() -> None:
    assert score_label(95) == "Excellent"
    assert score_label(90) == "Excellent"
    assert score_label(85) == "Very Good"
    assert score_label(75) == "Good"
    assert score_label(65) == "Average"
    assert score_label(59) == "Low Priority"


def test_pronounceability_penalizes_digits_hyphens_and_clusters() -> None:
    clean = compute_pronounceability_score("kestrel")
    with_digits = compute_pronounceability_score("kestrel99")
    with_hyphen = compute_pronounceability_score("kes-trel")
    with_cluster = compute_pronounceability_score("xkcdqzx")
    assert clean > with_digits
    assert clean > with_hyphen
    assert clean > with_cluster


def test_length_score_prefers_shorter_names() -> None:
    assert compute_length_score("vora") > compute_length_score("verylongstartupdomain")


def test_weights_renormalize_when_trend_is_inactive() -> None:
    res = compute_domain_score(
        ScoringFactorsInput(
            sld="lumina",
            tld=".ai",
            best_reg_price_usd=Decimal("68.00"),
            brandability=88,
            memorability=85,
            industry_relevance=90,
            trend_relevance=None,
        )
    )
    assert res.trend_active is False
    eff_sum = sum(f.effective_weight for f in res.factors)
    assert round(eff_sum, 1) == 100.0
    trend_factor = next(f for f in res.factors if f.key == "trend_relevance")
    assert trend_factor.raw_score is None
    assert trend_factor.effective_weight == 0.0
    assert trend_factor.method == "inactive"


def test_trend_factor_included_when_provided() -> None:
    res = compute_domain_score(
        ScoringFactorsInput(
            sld="lumina",
            tld=".ai",
            best_reg_price_usd=Decimal("68.00"),
            brandability=88,
            memorability=85,
            industry_relevance=90,
            trend_relevance=92,
        )
    )
    assert res.trend_active is True
    trend_factor = next(f for f in res.factors if f.key == "trend_relevance")
    assert trend_factor.raw_score == 92
    assert trend_factor.effective_weight == 10.0
