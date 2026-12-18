"""Pure Python domain normalization, search classification, variations, and keyset cursors."""

from __future__ import annotations

import base64
import contextlib
import json
import re
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Any

from app.modules.domains.core.models import FeedSort, SearchClassification
from app.shared import ValidationError

_FULL_DOMAIN_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?(?:\.[a-z]{2,24})+$")
_SINGLE_TOKEN_RE = re.compile(r"^[a-z0-9-]{1,40}$")
_NON_LABEL_CHARS_RE = re.compile(r"[^a-z0-9-]+")

POPULAR_TLDS: tuple[str, ...] = (
    ".com",
    ".ai",
    ".io",
    ".co",
    ".dev",
    ".app",
    ".in",
    ".xyz",
    ".tech",
)

_PREFIXES: tuple[str, ...] = ("get", "use", "try", "go", "my", "open", "hey")
_SUFFIXES: tuple[str, ...] = ("hq", "labs", "app", "hub", "flow", "base", "ly", "stack")
_TLD_HACK_SUFFIXES: tuple[str, ...] = ("ai", "io", "co", "dev", "app", "in")


def normalize_domain_input(raw: str) -> str:
    """Normalize raw domain/search string (strips scheme, path, trailing dot, IDNA-aware)."""
    cleaned = raw.strip().lower()
    for prefix in ("https://", "http://"):
        if cleaned.startswith(prefix):
            cleaned = cleaned[len(prefix) :]
    cleaned = cleaned.split("/", 1)[0].split("?", 1)[0].split("#", 1)[0]
    cleaned = cleaned.rstrip(".")
    if "." in cleaned and " " not in cleaned:
        with contextlib.suppress(UnicodeError):
            cleaned = cleaned.encode("idna").decode("ascii")
    return cleaned


def classify_search_input(raw: str) -> tuple[SearchClassification, str]:
    """Classify input into full_domain, single keyword, or multi-word startup idea."""
    normalized = normalize_domain_input(raw)
    if not normalized:
        raise ValidationError("Search query cannot be empty.")

    if _FULL_DOMAIN_RE.match(normalized):
        return ("full_domain", normalized)

    if " " not in normalized and _SINGLE_TOKEN_RE.match(normalized):
        return ("keyword", normalized)

    return ("idea", normalized)


def extract_seed_tokens(classification: SearchClassification, normalized: str) -> list[str]:
    """Extract clean alphanumeric label tokens for deterministic variations."""
    if classification == "full_domain":
        sld = normalized.split(".", 1)[0]
        return [sld] if sld else []

    words = [_NON_LABEL_CHARS_RE.sub("", w).strip("-") for w in re.split(r"[\s,.;:/]+", normalized)]
    tokens = [w for w in words if len(w) >= 2]
    return tokens[:4]


def generate_domain_candidates(
    classification: SearchClassification,
    normalized: str,
    *,
    preferred_tld: str | None = None,
) -> tuple[list[str], list[str]]:
    """Return (exact_or_primary_domains, deterministic_variations) without duplicates."""
    tlds = list(POPULAR_TLDS)
    if preferred_tld:
        norm_tld = (
            preferred_tld.lower() if preferred_tld.startswith(".") else f".{preferred_tld.lower()}"
        )
        if norm_tld in tlds:
            tlds.remove(norm_tld)
        tlds.insert(0, norm_tld)

    seen: set[str] = set()
    exact: list[str] = []
    variations: list[str] = []

    def _add(target: list[str], domain: str) -> None:
        if domain not in seen and _FULL_DOMAIN_RE.match(domain):
            seen.add(domain)
            target.append(domain)

    if classification == "full_domain":
        _add(exact, normalized)
        sld = normalized.split(".", 1)[0]
        for tld in tlds:
            _add(exact, f"{sld}{tld}")
        for suffix in _SUFFIXES[:4]:
            _add(variations, f"{sld}{suffix}{tlds[0]}")
        return (exact, variations[:12])

    tokens = extract_seed_tokens(classification, normalized)
    if not tokens:
        return ([], [])

    primary_stem = "".join(tokens[:2]) if len(tokens) > 1 else tokens[0]
    for tld in tlds[:6]:
        _add(exact, f"{primary_stem}{tld}")

    base = tokens[0]
    for prefix in _PREFIXES[:4]:
        _add(variations, f"{prefix}{base}{tlds[0]}")
        if len(tlds) > 1:
            _add(variations, f"{prefix}{base}{tlds[1]}")
    for suffix in _SUFFIXES[:5]:
        _add(variations, f"{base}{suffix}{tlds[0]}")
    for hack in _TLD_HACK_SUFFIXES:
        if len(base) > len(hack) + 2 and base.endswith(hack):
            stem = base[: -len(hack)]
            _add(variations, f"{stem}.{hack}")

    return (exact, variations[:16])


@dataclass(frozen=True, slots=True)
class KeysetCursor:
    sort: FeedSort
    value: str | int | None
    id: int


def encode_cursor(cursor: KeysetCursor) -> str:
    payload = json.dumps(
        {"s": cursor.sort, "v": cursor.value, "id": cursor.id},
        separators=(",", ":"),
    ).encode("utf-8")
    return base64.urlsafe_b64encode(payload).decode("ascii").rstrip("=")


def decode_cursor(token: str, expected_sort: FeedSort) -> KeysetCursor:
    """Decode and validate keyset cursor token against the active sort order."""
    try:
        padded = token + "=" * (-len(token) % 4)
        raw = base64.urlsafe_b64decode(padded.encode("ascii")).decode("utf-8")
        data: dict[str, Any] = json.loads(raw)
        if data.get("s") != expected_sort:
            raise ValueError("Sort mismatch")
        item_id = int(data["id"])
        val = data.get("v")
        if val is not None and not isinstance(val, (str, int)):
            raise ValueError("Invalid cursor value")
        return KeysetCursor(sort=expected_sort, value=val, id=item_id)
    except Exception as exc:
        raise ValidationError("Invalid pagination cursor.") from exc


def cursor_value_for_item(
    sort: FeedSort,
    *,
    score_total: int | None,
    best_reg_price_usd: Decimal | None,
    best_renew_price_usd: Decimal | None,
    best_three_year_cost_usd: Decimal | None,
    length: int,
    created_at: datetime,
) -> str | int | None:
    if sort == "score_desc":
        return score_total
    if sort == "reg_price_asc":
        return str(best_reg_price_usd) if best_reg_price_usd is not None else None
    if sort == "renew_price_asc":
        return str(best_renew_price_usd) if best_renew_price_usd is not None else None
    if sort == "three_year_asc":
        return str(best_three_year_cost_usd) if best_three_year_cost_usd is not None else None
    if sort == "length_asc":
        return length
    return created_at.isoformat()
