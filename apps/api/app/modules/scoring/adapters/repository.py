"""Async SQLAlchemy repository for reading cached domain scores."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.modules.scoring.adapters.models import DomainScoreModel
from app.modules.scoring.core.calculator import DomainScoreResult, FactorScore


class SqlAlchemyScoreRepository:
    """Implements ScoreReadPort using PostgreSQL."""

    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self._session_factory = session_factory

    async def get_domain_score(self, domain_id: int) -> DomainScoreResult | None:
        async with self._session_factory() as session:
            row = (
                await session.execute(
                    select(DomainScoreModel).where(DomainScoreModel.domain_id == domain_id)
                )
            ).scalar_one_or_none()
            if row is None:
                return None
            factors = tuple(
                FactorScore(
                    key=str(f["key"]),
                    label=str(f["label"]),
                    raw_score=int(f["raw_score"]) if f.get("raw_score") is not None else None,
                    base_weight=int(f["base_weight"]),
                    effective_weight=float(f["effective_weight"]),
                    weighted_contribution=float(f["weighted_contribution"]),
                    method=str(f["method"]),
                )
                for f in row.factors
            )
            return DomainScoreResult(
                total=row.total,
                label=row.label,
                weights_version=row.weights_version,
                model=row.model,
                prompt_version=row.prompt_version,
                trend_active=row.trend_active,
                factors=factors,
            )
