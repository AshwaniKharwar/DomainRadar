# DomainRadar — Build Plan

## Scope

Build **DomainRadar**, a free, AI-powered Domain Discovery and Price Comparison web application monetized through affiliate registrar links, using a lean modular monolith architecture:

- **Frontend (`apps/web`):** Next.js (App Router, TypeScript strict), Tailwind CSS, shadcn/ui-style primitives, Geist font, Zod (forms), `openapi-typescript` + `openapi-fetch`, `dependency-cruiser`, Vitest + RTL, Playwright + axe.
- **Backend (`apps/api`):** Python 3.12+, FastAPI, Pydantic v2, `pydantic-settings`, `httpx`, SQLAlchemy 2.0 (async + `asyncpg`), Alembic (`pg_trgm`), Celery + PostgreSQL DB-backed Beat (`sqlalchemy-celery-beat`) + Flower, split Redis (`redis-broker` `noeviction` and `redis-cache` `allkeys-lru`), `structlog`, `import-linter`, `pytest` + `respx`.
- **Single-Origin Proxy & Production Target:** Caddy in local Docker Compose routing `/api/v1/*` and `/go/*` to FastAPI and `/*` to Next.js; production target is AWS ECS/Fargate + ALB with RDS PostgreSQL and ElastiCache Redis.

## Milestones

- **M0 (Foundation):** Monorepo layout, tooling, Docker Compose + Caddy, settings validation, logging/correlation IDs, health/readiness endpoints, error normalization, OpenAPI → TS client + drift check, design tokens + app shell, `import-linter` + `dependency-cruiser`, Alembic baseline, ADRs, CI.
- **M1 (Discovery on demo data):** Core domain/industry/registrar/price/score schemas, `seed-demo` (200+ domains, 10 industries), Discovery feed with URL-synced filters & keyset pagination, homepage + search classification, industry pages, domain detail, `localStorage` saved domains, static pages, Playwright + axe E2E.
- **M2 (Live availability & pricing):** Provider docs verification (`docs/providers/`), 2–4 registrar adapters + contract tests, resilient HTTP wrapper + circuit breaker + token-bucket rate limit, RDAP/DNS prefilter, Redis cache-aside, Celery price/availability sync, USD/INR conversion, `/go/{registrar}/{domain}` affiliate redirect + click logging.
- **M3 (Intelligence):** Versioned deterministic + Gemini (`google-genai`) scoring, `/generate` with Turnstile, quotas, `ai_usage` tracking + `AI_MONTHLY_BUDGET_USD` kill-switch, discovery pipeline, `job_runs`, Flower.
- **M4 (Trends, accounts, alerts):** Verified trend sources (HN, GitHub, tech RSS), `/trending`, FastAPI-owned Google OAuth + httpOnly session + CSRF, account sync, collections, CSV export, Resend email alerts + `due_at` 1-minute Celery sweeper.
- **M5 (Admin, SEO, hardening):** Protected `/admin` + audit log, editable versioned scoring weights, DB-driven sitemap/robots + ISR revalidation webhook, extension/registrar pages with index thresholds, consent-gated Plausible analytics, retention jobs, load test, `DEPLOYMENT.md`.
- **M6 (Auctions — GATED):** Executed only if written marketplace data access is confirmed in `docs/providers/auctions/`.

## Key Risks

1. **Provider API & affiliate access:** Live registrar pricing, affiliate templates, and rate limits must come strictly from `docs/providers/` and verified official docs. M2 cannot begin without them.
2. **Ephemeral availability & stale cache:** Domains sell quickly; availability results must always carry `checked_at` and `source`, and Today's Picks must be re-verified on schedule.
3. **AI cost runaway:** Mitigated via per-IP/user quotas, Turnstile, response caching, token caps, and `AI_MONTHLY_BUDGET_USD` kill-switch (M3).
4. **Local vs sandbox toolchain differences:** System `python3` is 3.15.3 while async/DB wheels target 3.12–3.13; `apps/api` pins `>=3.12,<3.14` managed by `uv`.

## Open Questions (Owner Inputs Needed)

- **Before M2:** Confirm 2–4 launch registrars (from Porkbun, Namecheap, Dynadot, NameSilo), supply `docs/providers/<registrar>/README.md`, API/sandbox credentials, affiliate link templates, and display FX rate source.
- **Before M3:** Supply Gemini API key, `GEMINI_MODEL`, `AI_MONTHLY_BUDGET_USD`, and Cloudflare Turnstile keys.
- **Before M4:** Supply Google OAuth credentials, Resend API key, and verified sender domain (SPF/DKIM/DMARC).
- **Before M5:** Supply Plausible configuration, production domain name, and legal review for Privacy Policy, Terms, and Affiliate Disclosure.
