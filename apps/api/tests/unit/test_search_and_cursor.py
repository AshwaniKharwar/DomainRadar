"""Unit tests for search input classification, candidate generation, and keyset cursors."""

import pytest

from app.modules.domains import (
    classify_search_input,
    decode_cursor,
    encode_cursor,
    generate_domain_candidates,
    normalize_domain_input,
)
from app.modules.domains.core.search import KeysetCursor
from app.shared import ValidationError


def test_normalize_domain_strips_scheme_and_trailing_dot() -> None:
    assert normalize_domain_input("HTTPS://Kestrel.AI/about.") == "kestrel.ai"


def test_classify_search_input_distinguishes_modes() -> None:
    assert classify_search_input("kestrel.ai") == ("full_domain", "kestrel.ai")
    assert classify_search_input("kestrel") == ("keyword", "kestrel")
    assert classify_search_input("ai agent observability tool") == (
        "idea",
        "ai agent observability tool",
    )


def test_classify_empty_search_raises_validation_error() -> None:
    with pytest.raises(ValidationError):
        classify_search_input("   ")


def test_generate_candidates_puts_preferred_tld_first_and_deduplicates() -> None:
    exact, variations = generate_domain_candidates("keyword", "kestrel", preferred_tld=".dev")
    assert exact[0] == "kestrel.dev"
    assert len(exact) == len(set(exact))
    assert len(variations) == len(set(variations))


def test_cursor_roundtrip_and_sort_mismatch_rejection() -> None:
    token = encode_cursor(KeysetCursor(sort="score_desc", value=88, id=42))
    decoded = decode_cursor(token, "score_desc")
    assert decoded.value == 88
    assert decoded.id == 42

    with pytest.raises(ValidationError):
        decode_cursor(token, "reg_price_asc")

    with pytest.raises(ValidationError):
        decode_cursor("not-valid-base64!", "score_desc")
