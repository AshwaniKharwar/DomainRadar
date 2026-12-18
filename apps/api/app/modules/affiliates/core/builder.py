"""Pure Python affiliate link builder with strict host and domain validation."""

from __future__ import annotations

import re
from dataclasses import dataclass
from urllib.parse import quote, urlencode, urlparse

_VALID_DOMAIN_RE = re.compile(
    r"^(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$"
)


@dataclass(frozen=True, slots=True)
class AffiliateTemplateConfig:
    """Allowlisted registrar affiliate URL configuration."""

    registrar_slug: str
    network: str
    affiliate_id: str
    url_template: str
    allowed_hosts: tuple[str, ...]
    tracking_params: dict[str, str]
    active: bool


def is_valid_domain_name(domain: str) -> bool:
    """Validate normalized lowercase ASCII/punycode domain name."""
    return bool(_VALID_DOMAIN_RE.match(domain))


def build_affiliate_url(config: AffiliateTemplateConfig, domain: str) -> str | None:
    """Render an affiliate URL strictly from allowlisted host + template."""
    if not config.active:
        return None
    normalized_domain = domain.strip().lower()
    if not is_valid_domain_name(normalized_domain):
        return None

    rendered = config.url_template.format(
        domain=quote(normalized_domain, safe="."),
        affiliate_id=quote(config.affiliate_id, safe=""),
    )
    parsed = urlparse(rendered)
    if parsed.scheme != "https" or parsed.hostname not in config.allowed_hosts:
        return None

    if config.tracking_params:
        sep = "&" if parsed.query else "?"
        rendered = f"{rendered}{sep}{urlencode(config.tracking_params)}"
    return rendered
