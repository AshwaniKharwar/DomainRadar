"""Celery Beat schedule defaults (seeded/reconciled into DB scheduler)."""

from typing import Any


def build_default_schedules() -> dict[str, dict[str, Any]]:
    """Return initial empty M0 schedule map; milestone tasks register schedules in M2+."""
    return {}
