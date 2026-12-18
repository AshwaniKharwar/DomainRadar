"""Pure Python deterministic demo catalog generator (240 invented domains, 10 industries)."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class SeedIndustry:
    slug: str
    name: str
    description: str
    related_slugs: tuple[str, ...]
    keywords: tuple[str, ...]
    stems: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class SeedExtension:
    tld: str
    label: str
    category: str
    min_years: int
    quality_score: int


@dataclass(frozen=True, slots=True)
class SeedRegistrar:
    slug: str
    name: str
    website_url: str
    supported_tlds: tuple[str, ...]
    verified_features: tuple[str, ...]
    # tld -> (register, renew, transfer, is_promo, promo_note)
    prices: dict[str, tuple[Decimal, Decimal, Decimal, bool, str | None]]


@dataclass(frozen=True, slots=True)
class SeedDomainSpec:
    name: str
    sld: str
    tld: str
    word_count: int
    has_numbers: bool
    has_hyphens: bool
    industry_slugs: tuple[str, ...]
    availability_status: str
    is_premium: bool
    is_featured: bool
    premium_price_usd: Decimal | None
    brandability: int
    memorability: int
    industry_relevance: int
    summary: str
    pronunciation_guide: str
    use_cases: tuple[str, ...]
    keywords: tuple[str, ...]
    days_ago: int


SEED_EXTENSIONS: tuple[SeedExtension, ...] = (
    SeedExtension(".com", "Commercial", "generic", 1, 100),
    SeedExtension(".ai", "Artificial Intelligence", "tech", 2, 90),
    SeedExtension(".io", "Technology / IO", "tech", 1, 85),
    SeedExtension(".co", "Company", "generic", 1, 80),
    SeedExtension(".dev", "Developer", "tech", 1, 82),
    SeedExtension(".app", "Application", "tech", 1, 80),
    SeedExtension(".in", "India", "country", 1, 78),
    SeedExtension(".xyz", "General Purpose", "generic", 1, 65),
    SeedExtension(".tech", "Technology", "tech", 1, 70),
    SeedExtension(".org", "Organization", "generic", 1, 84),
)

SEED_INDUSTRIES: tuple[SeedIndustry, ...] = (
    SeedIndustry(
        slug="artificial-intelligence",
        name="Artificial Intelligence",
        description=(
            "Foundation models, inference infrastructure, evaluation tooling, "
            "and applied AI software."
        ),
        related_slugs=("ai-agents", "developer-tools", "saas"),
        keywords=("inference", "evals", "vector", "modelops", "rag", "embeddings"),
        stems=(
            "kestrel",
            "tenzor",
            "luvon",
            "syntra",
            "velox",
            "quorum",
            "axion",
            "coval",
            "neura",
            "prism",
            "lumina",
            "vectr",
            "verge",
            "brisk",
            "lattice",
            "meridian",
            "sable",
            "orbit",
            "tactile",
            "glyph",
            "claro",
            "vanta",
            "marrow",
            "solis",
        ),
    ),
    SeedIndustry(
        slug="ai-agents",
        name="AI Agents",
        description=(
            "Autonomous workflows, agent orchestration, tool-use sandboxes, and multi-agent memory."
        ),
        related_slugs=("artificial-intelligence", "developer-tools", "saas"),
        keywords=("orchestration", "agentic", "workflow", "tooluse", "copilot", "swarm"),
        stems=(
            "relay",
            "steward",
            "envoy",
            "pilot",
            "cairn",
            "tasker",
            "runbook",
            "harbor",
            "beacon",
            "marshal",
            "courier",
            "vouch",
            "stride",
            "switch",
            "tether",
            "helm",
            "herald",
            "scry",
            "talon",
            "plumb",
            "ferry",
            "rover",
            "warden",
            "guide",
        ),
    ),
    SeedIndustry(
        slug="developer-tools",
        name="Developer Tools",
        description=(
            "SDKs, local sandboxes, CI/CD pipelines, observability, and API testing platforms."
        ),
        related_slugs=("saas", "artificial-intelligence", "cybersecurity"),
        keywords=("cli", "telemetry", "linter", "runtime", "sdk", "pipeline"),
        stems=(
            "anvil",
            "trace",
            "forge",
            "stack",
            "cargo",
            "crate",
            "patch",
            "diff",
            "lint",
            "probe",
            "shunt",
            "bench",
            "shard",
            "socket",
            "spool",
            "kernel",
            "frame",
            "parse",
            "codec",
            "buildr",
            "hook",
            "pipe",
            "scope",
            "branch",
        ),
    ),
    SeedIndustry(
        slug="saas",
        name="SaaS",
        description=(
            "B2B operational software, billing systems, customer onboarding, "
            "and team collaboration."
        ),
        related_slugs=("developer-tools", "fintech", "ecommerce-d2c"),
        keywords=("billing", "workflow", "portal", "workspace", "crm", "metrics"),
        stems=(
            "cadence",
            "ledger",
            "folio",
            "parlor",
            "bench",
            "metric",
            "canopy",
            "tempo",
            "plaza",
            "slate",
            "binder",
            "roster",
            "brief",
            "mosaic",
            "tally",
            "summit",
            "verve",
            "chord",
            "draft",
            "pivot",
            "kiosk",
            "pulse",
            "dock",
            "shelf",
        ),
    ),
    SeedIndustry(
        slug="fintech",
        name="FinTech",
        description=(
            "Treasury automation, payments infrastructure, reconciliation, and compliance APIs."
        ),
        related_slugs=("saas", "cybersecurity", "ecommerce-d2c"),
        keywords=("treasury", "payouts", "ledger", "kyc", "settlement", "escrow"),
        stems=(
            "mint",
            "vault",
            "clear",
            "settle",
            "remit",
            "bullion",
            "escrow",
            "par",
            "prime",
            "float",
            "audit",
            "credit",
            "tender",
            "yield",
            "bond",
            "coin",
            "check",
            "trust",
            "basis",
            "margin",
            "delta",
            "bankr",
            "krona",
            "penny",
        ),
    ),
    SeedIndustry(
        slug="healthtech",
        name="HealthTech",
        description=(
            "Clinical workflow software, patient scheduling, diagnostics, and telehealth tools."
        ),
        related_slugs=("artificial-intelligence", "saas", "agritech"),
        keywords=("triage", "careops", "diagnostics", "charting", "vitals", "telehealth"),
        stems=(
            "care",
            "pulse",
            "chart",
            "remedy",
            "vital",
            "clinic",
            "mend",
            "ward",
            "nurse",
            "triage",
            "dose",
            "calm",
            "thera",
            "halo",
            "balm",
            "sana",
            "flora",
            "medix",
            "bion",
            "lumen",
            "quill",
            "haven",
            "aid",
            "curo",
        ),
    ),
    SeedIndustry(
        slug="edtech",
        name="EdTech",
        description=(
            "Interactive learning platforms, cohort management, assessments, and skill labs."
        ),
        related_slugs=("saas", "artificial-intelligence", "ai-agents"),
        keywords=("cohort", "tutor", "quiz", "curriculum", "skill", "campus"),
        stems=(
            "study",
            "chalk",
            "scholar",
            "tutor",
            "lesson",
            "atlas",
            "quizz",
            "grade",
            "campus",
            "folio",
            "primer",
            "mentor",
            "cohort",
            "draft",
            "slate",
            "lyceum",
            "learn",
            "craft",
            "skill",
            "lexis",
            "vocab",
            "story",
            "note",
            "desk",
        ),
    ),
    SeedIndustry(
        slug="cybersecurity",
        name="Cybersecurity",
        description=(
            "Cloud posture management, secrets scanning, identity governance, and threat response."
        ),
        related_slugs=("developer-tools", "fintech", "saas"),
        keywords=("zero-trust", "posture", "vault", "siem", "identity", "secrets"),
        stems=(
            "cipher",
            "bastion",
            "aegis",
            "sentry",
            "guard",
            "armor",
            "shield",
            "watch",
            "lock",
            "key",
            "vault",
            "proxy",
            "sonar",
            "scan",
            "cloak",
            "trace",
            "sigil",
            "fence",
            "palis",
            "rampart",
            "vanguard",
            "trust",
            "check",
            "seal",
        ),
    ),
    SeedIndustry(
        slug="ecommerce-d2c",
        name="E-commerce & D2C",
        description=(
            "Headless storefronts, fulfillment routing, subscription commerce, and retention tools."
        ),
        related_slugs=("saas", "fintech", "agritech"),
        keywords=("checkout", "fulfill", "cart", "bundles", "loyalty", "returns"),
        stems=(
            "cart",
            "shelf",
            "crate",
            "parcel",
            "ship",
            "store",
            "boutique",
            "mercant",
            "stock",
            "bundle",
            "order",
            "pack",
            "aisle",
            "basket",
            "label",
            "tag",
            "trade",
            "goods",
            "brand",
            "craft",
            "shop",
            "drop",
            "pick",
            "curate",
        ),
    ),
    SeedIndustry(
        slug="agritech",
        name="AgriTech",
        description=(
            "Precision irrigation, crop telemetry, supply chain traceability, and farm analytics."
        ),
        related_slugs=("healthtech", "ecommerce-d2c", "artificial-intelligence"),
        keywords=("soil", "yield", "irrigation", "harvest", "agronomy", "trace"),
        stems=(
            "soil",
            "crop",
            "yield",
            "harvest",
            "acre",
            "grove",
            "terra",
            "loam",
            "seed",
            "sprout",
            "furrow",
            "meadow",
            "grain",
            "orchard",
            "root",
            "bloom",
            "flora",
            "leaf",
            "rain",
            "brook",
            "pasture",
            "barn",
            "till",
            "verde",
        ),
    ),
)

_ALL_TLDS = tuple(e.tld for e in SEED_EXTENSIONS)

SEED_REGISTRARS: tuple[SeedRegistrar, ...] = (
    SeedRegistrar(
        slug="porkbun-demo",
        name="Porkbun (Demo)",
        website_url="https://porkbun.com",
        supported_tlds=_ALL_TLDS,
        verified_features=("Free WHOIS privacy", "Free SSL", "DNSSEC", "Demo data"),
        prices={
            ".com": (Decimal("10.88"), Decimal("10.88"), Decimal("10.88"), False, None),
            ".ai": (Decimal("68.00"), Decimal("68.00"), Decimal("68.00"), False, "2-yr minimum"),
            ".io": (Decimal("36.00"), Decimal("36.00"), Decimal("36.00"), False, None),
            ".co": (Decimal("12.99"), Decimal("24.99"), Decimal("24.99"), True, "1st yr promo"),
            ".dev": (Decimal("12.00"), Decimal("12.00"), Decimal("12.00"), False, None),
            ".app": (Decimal("14.00"), Decimal("14.00"), Decimal("14.00"), False, None),
            ".in": (Decimal("7.99"), Decimal("7.99"), Decimal("7.99"), False, None),
            ".xyz": (Decimal("2.49"), Decimal("12.99"), Decimal("12.99"), True, "1st yr promo"),
            ".tech": (Decimal("4.99"), Decimal("38.00"), Decimal("38.00"), True, "Renews higher"),
            ".org": (Decimal("10.74"), Decimal("10.74"), Decimal("10.74"), False, None),
        },
    ),
    SeedRegistrar(
        slug="namecheap-demo",
        name="Namecheap (Demo)",
        website_url="https://www.namecheap.com",
        supported_tlds=_ALL_TLDS,
        verified_features=("Free domain privacy", "2FA support", "Email forwarding", "Demo data"),
        prices={
            ".com": (Decimal("9.58"), Decimal("15.88"), Decimal("10.98"), True, "1st yr promo"),
            ".ai": (Decimal("74.98"), Decimal("74.98"), Decimal("74.98"), False, "2-yr minimum"),
            ".io": (Decimal("34.98"), Decimal("44.98"), Decimal("39.98"), True, "1st yr promo"),
            ".co": (Decimal("11.98"), Decimal("29.98"), Decimal("27.98"), True, "1st yr promo"),
            ".dev": (Decimal("13.98"), Decimal("16.98"), Decimal("14.98"), False, None),
            ".app": (Decimal("15.98"), Decimal("17.98"), Decimal("15.98"), False, None),
            ".in": (Decimal("8.98"), Decimal("11.98"), Decimal("9.98"), False, None),
            ".xyz": (Decimal("2.00"), Decimal("14.98"), Decimal("13.98"), True, "1st yr promo"),
            ".tech": (Decimal("3.98"), Decimal("44.98"), Decimal("42.98"), True, "Renews higher"),
            ".org": (Decimal("9.98"), Decimal("14.98"), Decimal("11.98"), True, "1st yr promo"),
        },
    ),
    SeedRegistrar(
        slug="dynadot-demo",
        name="Dynadot (Demo)",
        website_url="https://www.dynadot.com",
        supported_tlds=_ALL_TLDS,
        verified_features=("Free privacy", "Bulk API", "Grace deletion", "Demo data"),
        prices={
            ".com": (Decimal("10.19"), Decimal("10.19"), Decimal("10.19"), False, None),
            ".ai": (Decimal("69.90"), Decimal("69.90"), Decimal("69.90"), False, "2-yr minimum"),
            ".io": (Decimal("32.99"), Decimal("35.99"), Decimal("34.99"), True, "1st yr promo"),
            ".co": (Decimal("13.99"), Decimal("23.50"), Decimal("23.50"), False, None),
            ".dev": (Decimal("11.99"), Decimal("11.99"), Decimal("11.99"), False, None),
            ".app": (Decimal("13.50"), Decimal("13.50"), Decimal("13.50"), False, None),
            ".in": (Decimal("7.49"), Decimal("7.49"), Decimal("7.49"), False, None),
            ".xyz": (Decimal("2.99"), Decimal("11.99"), Decimal("11.99"), False, None),
            ".tech": (Decimal("6.99"), Decimal("34.00"), Decimal("34.00"), True, "1st yr promo"),
            ".org": (Decimal("10.49"), Decimal("10.49"), Decimal("10.49"), False, None),
        },
    ),
    SeedRegistrar(
        slug="namesilo-demo",
        name="NameSilo (Demo)",
        website_url="https://www.namesilo.com",
        supported_tlds=(".com", ".ai", ".io", ".co", ".dev", ".app", ".xyz", ".tech", ".org"),
        verified_features=("Free WHOIS privacy", "Domain Defender", "Flat renewal", "Demo data"),
        prices={
            ".com": (Decimal("11.79"), Decimal("11.79"), Decimal("11.79"), False, None),
            ".ai": (Decimal("72.00"), Decimal("72.00"), Decimal("72.00"), False, "2-yr minimum"),
            ".io": (Decimal("37.99"), Decimal("37.99"), Decimal("37.99"), False, None),
            ".co": (Decimal("19.99"), Decimal("22.99"), Decimal("22.99"), False, None),
            ".dev": (Decimal("13.49"), Decimal("13.49"), Decimal("13.49"), False, None),
            ".app": (Decimal("15.49"), Decimal("15.49"), Decimal("15.49"), False, None),
            ".xyz": (Decimal("2.89"), Decimal("10.99"), Decimal("10.99"), True, "1st yr promo"),
            ".tech": (Decimal("5.99"), Decimal("32.99"), Decimal("32.99"), True, "1st yr promo"),
            ".org": (Decimal("10.79"), Decimal("10.79"), Decimal("10.79"), False, None),
        },
    ),
)

_MODIFIERS_TWO_WORD: tuple[str, ...] = (
    "grid",
    "ops",
    "flow",
    "labs",
    "hub",
    "base",
    "kit",
    "mesh",
    "sync",
    "cast",
    "core",
    "nest",
    "desk",
    "path",
    "loop",
    "way",
)


def _pronunciation_hint(sld: str) -> str:
    clean = sld.replace("-", " ")
    if len(clean) <= 5:
        return clean.upper()
    mid = len(clean) // 2
    return f"{clean[:mid]}-{clean[mid:]}"


def build_demo_domain_specs() -> list[SeedDomainSpec]:
    """Generate 240 deterministic, clearly fictional demo domain specs across 10 industries."""
    specs: list[SeedDomainSpec] = []
    seen_names: set[str] = set()
    tld_cycle = (".com", ".ai", ".io", ".dev", ".app", ".co", ".in", ".xyz", ".tech", ".org")

    for ind_idx, ind in enumerate(SEED_INDUSTRIES):
        for slot in range(24):
            stem = ind.stems[slot % len(ind.stems)]
            tld = tld_cycle[(ind_idx + slot) % len(tld_cycle)]

            # Ensure varied characteristics: single-word, two-word, short (<=6), numbers, hyphens
            if slot < 8:
                # Short / single-word clean names
                sld = stem[:6] if len(stem) > 6 and slot % 2 == 0 else stem
                word_count = 1
                has_numbers = False
                has_hyphens = False
            elif slot < 19:
                # Two-word compound names
                mod = _MODIFIERS_TWO_WORD[(ind_idx + slot) % len(_MODIFIERS_TWO_WORD)]
                sld = f"{stem}{mod}"
                word_count = 2
                has_numbers = False
                has_hyphens = False
            elif slot < 21:
                # Hyphenated two-word names (to test exclude_hyphens)
                mod = _MODIFIERS_TWO_WORD[(ind_idx + slot) % len(_MODIFIERS_TWO_WORD)]
                sld = f"{stem}-{mod}"
                word_count = 2
                has_numbers = False
                has_hyphens = True
            else:
                # Numbered names (to test exclude_numbers)
                sld = f"{stem}{(slot % 3) + 2}"
                word_count = 1
                has_numbers = True
                has_hyphens = False

            name = f"{sld}{tld}"
            if name in seen_names:
                sld = f"{stem}x{slot}"
                name = f"{sld}{tld}"
            seen_names.add(name)

            digest = int(hashlib.sha256(name.encode("utf-8")).hexdigest()[:8], 16)
            # Status distribution: ~210 available, ~15 taken, ~15 premium
            if slot == 22:
                status = "taken"
                is_premium = False
                premium_price = None
            elif slot == 23:
                status = "available"
                is_premium = True
                premium_price = Decimal(str(249 + (digest % 7) * 100))
            else:
                status = "available"
                is_premium = False
                premium_price = None

            is_featured = status == "available" and not is_premium and slot in (0, 1, 2, 8)

            brandability = 72 + (digest % 24)
            memorability = 70 + ((digest >> 4) % 25)
            industry_relevance = 76 + ((digest >> 8) % 22)

            secondary_ind = ind.related_slugs[0] if slot % 4 == 0 else None
            ind_slugs = (ind.slug, secondary_ind) if secondary_ind else (ind.slug,)

            kw_pair = (
                ind.keywords[slot % len(ind.keywords)],
                ind.keywords[(slot + 1) % len(ind.keywords)],
                tld.lstrip("."),
            )
            specs.append(
                SeedDomainSpec(
                    name=name,
                    sld=sld,
                    tld=tld,
                    word_count=word_count,
                    has_numbers=has_numbers,
                    has_hyphens=has_hyphens,
                    industry_slugs=ind_slugs,
                    availability_status=status,
                    is_premium=is_premium,
                    is_featured=is_featured,
                    premium_price_usd=premium_price,
                    brandability=brandability,
                    memorability=memorability,
                    industry_relevance=industry_relevance,
                    summary=(
                        f"Demo catalog entry tailored for {ind.name.lower()} products "
                        f"and developer-facing launches."
                    ),
                    pronunciation_guide=_pronunciation_hint(sld),
                    use_cases=(
                        f"{ind.name} SaaS platform",
                        f"B2B {ind.keywords[slot % len(ind.keywords)]} product",
                    ),
                    keywords=kw_pair,
                    days_ago=(ind_idx * 2 + slot) % 30,
                )
            )
    return specs
