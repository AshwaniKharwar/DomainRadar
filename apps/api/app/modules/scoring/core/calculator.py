"""Pure deterministic domain scoring math, weight renormalization, and breakdown DTOs."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from decimal import Decimal

DEFAULT_WEIGHTS: dict[str, int] = {
    "brandability": 20,
    "memorability": 15,
    "pronounceability": 15,
    "length": 10,
    "industry_relevance": 15,
    "trend_relevance": 10,
    "extension_quality": 10,
    "affordability": 5,
}

# Extension baseline quality scores (0-100) from curated TLD tiers.
EXTENSION_QUALITY_SCORES: dict[str, int] = {
    ".com": 100,
    ".ai": 90,
    ".io": 85,
    ".co": 80,
    ".dev": 82,
    ".app": 80,
    ".in": 78,
    ".tech": 70,
    ".xyz": 65,
    ".org": 84,
}

_VOWELS = frozenset("aeiouy")
_HARD_CONSONANT_CLUSTER_RE = re.compile(r"[bcdfghjklmnpqrstvwxz]{4,}", re.IGNORECASE)
_REPEATED_CHAR_RE = re.compile(r"(.)\1\1")


@dataclass(frozen=True, slots=True)
class ScoringFactorsInput:
    """Inputs required to compute deterministic and subjective score factors."""

    sld: str
    tld: str
    best_reg_price_usd: Decimal | None = None
    # Subjective scores (0-100); in demo mode deterministic heuristics or seeded values,
    # in M3 supplied by LLMClient with temperature=0.
    brandability: int | None = None
    memorability: int | None = None
    industry_relevance: int | None = None
    trend_relevance: int | None = None


@dataclass(frozen=True, slots=True)
class FactorScore:
    """Single scoring factor entry exposed to UI breakdown."""

    key: str
    label: str
    raw_score: int | None
    base_weight: int
    effective_weight: float
    weighted_contribution: float
    method: str  # "deterministic" | "llm" | "demo" | "inactive"


@dataclass(frozen=True, slots=True)
class DomainScoreResult:
    """Complete transparent score result with disclaimer and metadata."""

    total: int
    label: str
    weights_version: str
    model: str
    prompt_version: str
    trend_active: bool
    factors: tuple[FactorScore, ...]


def score_label(total: int) -> str:
    """Map 0-100 score to product tier label (Section 6.6)."""
    if total >= 90:
        return "Excellent"
    if total >= 80:
        return "Very Good"
    if total >= 70:
        return "Good"
    if total >= 60:
        return "Average"
    return "Low Priority"


def compute_length_score(sld: str) -> int:
    """Score domain label length (shorter brandable names score higher)."""
    n = len(sld)
    if n <= 4:
        return 100
    if n <= 6:
        return 92
    if n <= 8:
        return 82
    if n <= 10:
        return 70
    if n <= 13:
        return 56
    if n <= 16:
        return 42
    return max(20, 42 - (n - 16) * 3)


def compute_extension_quality_score(tld: str) -> int:
    """Return configured quality score (0-100) for a normalized TLD like '.com'."""
    normalized = tld.lower() if tld.startswith(".") else f".{tld.lower()}"
    return EXTENSION_QUALITY_SCORES.get(normalized, 55)


def compute_pronounceability_score(sld: str) -> int:
    """Deterministic pronounceability heuristic penalizing digits, hyphens, clusters."""
    clean = sld.lower()
    if not clean:
        return 0

    score = 88
    alpha_chars = [c for c in clean if c.isalpha()]
    digits = sum(1 for c in clean if c.isdigit())
    hyphens = clean.count("-")

    if digits:
        score -= min(35, digits * 12)
    if hyphens:
        score -= min(30, hyphens * 15)
    if _REPEATED_CHAR_RE.search(clean):
        score -= 15
    if _HARD_CONSONANT_CLUSTER_RE.search(clean):
        score -= 18

    if alpha_chars:
        vowel_ratio = sum(1 for c in alpha_chars if c in _VOWELS) / len(alpha_chars)
        if vowel_ratio < 0.2 or vowel_ratio > 0.72:
            score -= 15
        elif 0.30 <= vowel_ratio <= 0.55:
            score += 8

    return max(10, min(100, score))


def compute_affordability_score(best_reg_price_usd: Decimal | None) -> int:
    """Score first-year registration affordability (0-100)."""
    if best_reg_price_usd is None:
        return 50
    price = float(best_reg_price_usd)
    if price <= 12.0:
        return 96
    if price <= 20.0:
        return 85
    if price <= 40.0:
        return 72
    if price <= 75.0:
        return 56
    if price <= 150.0:
        return 38
    return 20


def _clamp_score(value: int) -> int:
    return max(0, min(100, value))


def compute_domain_score(
    factors_input: ScoringFactorsInput,
    *,
    weights: dict[str, int] | None = None,
    weights_version: str = "v1-default",
    model: str = "deterministic-demo",
    prompt_version: str = "demo-v1",
    subjective_method: str = "demo",
) -> DomainScoreResult:
    """Compute transparent 0-100 score, renormalizing weights if trend data is absent."""
    w = weights or DEFAULT_WEIGHTS

    length_val = compute_length_score(factors_input.sld)
    ext_val = compute_extension_quality_score(factors_input.tld)
    pronounce_val = compute_pronounceability_score(factors_input.sld)
    afford_val = compute_affordability_score(factors_input.best_reg_price_usd)

    brand_val = _clamp_score(
        factors_input.brandability
        if factors_input.brandability is not None
        else round((length_val * 0.5) + (pronounce_val * 0.5))
    )
    memo_val = _clamp_score(
        factors_input.memorability
        if factors_input.memorability is not None
        else round((length_val * 0.6) + (pronounce_val * 0.4))
    )
    ind_val = _clamp_score(
        factors_input.industry_relevance if factors_input.industry_relevance is not None else 75
    )

    trend_active = factors_input.trend_relevance is not None
    trend_val = (
        _clamp_score(factors_input.trend_relevance)
        if factors_input.trend_relevance is not None
        else None
    )

    active_weight_sum = sum(
        weight for key, weight in w.items() if key != "trend_relevance" or trend_active
    )
    if active_weight_sum <= 0:
        active_weight_sum = 100

    specs: list[tuple[str, str, int | None, str]] = [
        ("brandability", "Brandability", brand_val, subjective_method),
        ("memorability", "Memorability", memo_val, subjective_method),
        ("pronounceability", "Pronounceability", pronounce_val, "deterministic"),
        ("length", "Length", length_val, "deterministic"),
        ("industry_relevance", "Industry Relevance", ind_val, subjective_method),
        (
            "trend_relevance",
            "Trend Relevance",
            trend_val,
            subjective_method if trend_active else "inactive",
        ),
        ("extension_quality", "Extension Quality", ext_val, "deterministic"),
        ("affordability", "Affordability", afford_val, "deterministic"),
    ]

    factor_results: list[FactorScore] = []
    weighted_sum = 0.0

    for key, label, raw_val, method in specs:
        base_w = w.get(key, 0)
        if raw_val is None:
            eff_w = 0.0
            contrib = 0.0
        else:
            eff_w = round((base_w / active_weight_sum) * 100.0, 2)
            contrib = round((raw_val * base_w) / active_weight_sum, 2)
            weighted_sum += (raw_val * base_w) / active_weight_sum

        factor_results.append(
            FactorScore(
                key=key,
                label=label,
                raw_score=raw_val,
                base_weight=base_w,
                effective_weight=eff_w,
                weighted_contribution=contrib,
                method=method,
            )
        )

    total = _clamp_score(math.floor(weighted_sum + 0.5))
    return DomainScoreResult(
        total=total,
        label=score_label(total),
        weights_version=weights_version,
        model=model,
        prompt_version=prompt_version,
        trend_active=trend_active,
        factors=tuple(factor_results),
    )
