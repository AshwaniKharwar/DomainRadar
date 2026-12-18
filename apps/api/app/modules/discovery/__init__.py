"""Public API for discovery module (pure core only)."""

from app.modules.discovery.core.seed_data import (
    SEED_EXTENSIONS,
    SEED_INDUSTRIES,
    SEED_REGISTRARS,
    build_demo_domain_specs,
)

__all__ = [
    "SEED_EXTENSIONS",
    "SEED_INDUSTRIES",
    "SEED_REGISTRARS",
    "build_demo_domain_specs",
]
