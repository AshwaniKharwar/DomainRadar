"""Public API for affiliates module (pure core only)."""

from app.modules.affiliates.core.builder import (
    AffiliateTemplateConfig,
    build_affiliate_url,
    is_valid_domain_name,
)

__all__ = [
    "AffiliateTemplateConfig",
    "build_affiliate_url",
    "is_valid_domain_name",
]
