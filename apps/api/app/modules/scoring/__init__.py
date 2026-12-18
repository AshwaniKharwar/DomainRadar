"""Public API for the scoring module (pure core contracts and calculators only)."""

from app.modules.scoring.core.calculator import (
    DEFAULT_WEIGHTS,
    DomainScoreResult,
    FactorScore,
    ScoringFactorsInput,
    compute_affordability_score,
    compute_domain_score,
    compute_extension_quality_score,
    compute_length_score,
    compute_pronounceability_score,
    score_label,
)
from app.modules.scoring.core.ports import ScoreReadPort

__all__ = [
    "DEFAULT_WEIGHTS",
    "DomainScoreResult",
    "FactorScore",
    "ScoreReadPort",
    "ScoringFactorsInput",
    "compute_affordability_score",
    "compute_domain_score",
    "compute_extension_quality_score",
    "compute_length_score",
    "compute_pronounceability_score",
    "score_label",
]
