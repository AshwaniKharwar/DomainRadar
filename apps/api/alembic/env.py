"""Async Alembic environment reading DATABASE_URL from validated settings."""

import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config

from app.infrastructure.db import Base
from app.infrastructure.settings import get_settings
from app.modules.affiliates.adapters.models import AffiliateLinkModel  # noqa: F401
from app.modules.domains.adapters.models import (  # noqa: F401
    DomainAvailabilityCheckModel,
    DomainAvailabilityModel,
    DomainIndustryModel,
    DomainModel,
    ExtensionModel,
    IndustryModel,
    KeywordModel,
)
from app.modules.pricing.adapters.models import (  # noqa: F401
    CurrencyRateModel,
    DomainPriceModel,
    PriceHistoryModel,
    RegistrarModel,
    RegistrarPriceModel,
)
from app.modules.scoring.adapters.models import (  # noqa: F401
    DomainScoreModel,
    ScoringWeightSetModel,
)

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata

_CELERY_BEAT_TABLES = frozenset(
    {
        "celery_intervalschedule",
        "celery_crontabschedule",
        "celery_solarschedule",
        "celery_clockedschedule",
        "celery_periodictask",
        "celery_periodictaskchanged",
    }
)


def include_object(
    _object: object,
    name: str | None,
    type_: str,
    _reflected: bool,
    _compare_to: object,
) -> bool:
    """Exclude tables managed externally by sqlalchemy-celery-beat from Alembic drift checks."""
    return not (type_ == "table" and name in _CELERY_BEAT_TABLES)


def _get_url() -> str:
    return get_settings().DATABASE_URL


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    context.configure(
        url=_get_url(),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
        include_object=include_object,
    )
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        compare_type=True,
        include_object=include_object,
    )
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    """Run migrations against an async engine with NullPool."""
    cfg = config.get_section(config.config_ini_section, {})
    cfg["sqlalchemy.url"] = _get_url()
    connectable = async_engine_from_config(
        cfg,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode."""
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
