"""Deterministic demo search adapter used ONLY when APP_MODE=demo."""

from __future__ import annotations

import hashlib
from datetime import UTC, datetime
from decimal import Decimal

from app.modules.domains.core.models import AvailabilityStatus, SearchCandidate
from app.modules.scoring import ScoringFactorsInput, compute_domain_score

_DEMO_TLD_BASELINE_PRICE: dict[str, Decimal] = {
    ".com": Decimal("10.88"),
    ".ai": Decimal("68.00"),
    ".io": Decimal("36.00"),
    ".co": Decimal("24.00"),
    ".dev": Decimal("12.00"),
    ".app": Decimal("14.00"),
    ".in": Decimal("7.99"),
    ".xyz": Decimal("2.49"),
    ".tech": Decimal("4.99"),
}


class DemoSearchAdapter:
    """Deterministic demo availability & price simulator for non-catalog search candidates."""

    def check_candidates(self, names: list[str]) -> list[SearchCandidate]:
        now = datetime.now(UTC)
        results: list[SearchCandidate] = []
        for name in names:
            sld, _, ext = name.partition(".")
            tld = f".{ext}" if ext else ".com"
            digest = int(hashlib.sha256(name.encode("utf-8")).hexdigest()[:8], 16)
            bucket = digest % 10
            if bucket < 6:
                status: AvailabilityStatus = "available"
            elif bucket < 9:
                status = "taken"
            else:
                status = "unknown"

            reg_price = _DEMO_TLD_BASELINE_PRICE.get(tld, Decimal("15.00"))
            score = compute_domain_score(
                ScoringFactorsInput(
                    sld=sld,
                    tld=tld,
                    best_reg_price_usd=reg_price,
                ),
                model="deterministic-demo",
                prompt_version="demo-v1",
                subjective_method="demo",
            ).total

            results.append(
                SearchCandidate(
                    name=name,
                    sld=sld,
                    tld=tld,
                    status=status,
                    source="demo",
                    checked_at=now,
                    in_catalog=False,
                    score_total=score,
                    best_reg_price_usd=reg_price if status == "available" else None,
                    cheapest_registrar_name="Porkbun (Demo)" if status == "available" else None,
                    is_demo=True,
                )
            )
        return results
