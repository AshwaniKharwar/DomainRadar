"""Pure Python ports for reading stored domain scores."""

from __future__ import annotations

from typing import Protocol

from app.modules.scoring.core.calculator import DomainScoreResult


class ScoreReadPort(Protocol):
    """Port for retrieving persisted domain score breakdowns."""

    async def get_domain_score(self, domain_id: int) -> DomainScoreResult | None: ...
