"""Unit tests for M1 deterministic demo seed catalog."""

from app.modules.discovery import SEED_INDUSTRIES, SEED_REGISTRARS, build_demo_domain_specs


def test_demo_seed_produces_over_200_unique_domains_across_10_industries() -> None:
    specs = build_demo_domain_specs()
    assert len(SEED_INDUSTRIES) == 10
    assert len(SEED_REGISTRARS) == 4
    assert len(specs) >= 200
    assert len({s.name for s in specs}) == len(specs)
    assert any(s.is_featured for s in specs)
    assert any(len(s.sld) <= 6 for s in specs)
    assert any(s.has_numbers for s in specs)
    assert any(s.has_hyphens for s in specs)
    assert any(s.is_premium for s in specs)
    assert any(s.availability_status == "taken" for s in specs)
