# Architecture

DomainRadar is structured as a **lean modular monolith** with a separate Next.js frontend and Celery worker/beat tier, served under a single origin.

## Top-Level Topology

- **Single-Origin Reverse Proxy:** Caddy locally (`infra/caddy/Caddyfile`) and AWS ALB in production route `/api/v1/*` and `/go/*` to FastAPI (`apps/api`), and all other routes to Next.js (`apps/web`). Next.js Server Components call FastAPI via `API_INTERNAL_URL`.
- **Data Tier:** PostgreSQL (with `pg_trgm`) for relational state and DB-backed Celery Beat schedules; `redis-broker` (`noeviction`) for Celery queues; `redis-cache` (`allkeys-lru`) for caching, single-flight locks, and rate limits.

## Backend Module Structure (`apps/api/app/modules/<feature>/`)

Each feature module follows:

- `core/` — pure Python entities, rules, use-case services, and `Protocol` ports. Zero imports from `fastapi`, `sqlalchemy`, `celery`, `redis`, `httpx`, `google.genai`, or `app.infrastructure`.
- `adapters/` — concrete SQLAlchemy repositories, external HTTP/LLM/provider adapters, and boundary mappers.
- `api.py` — thin FastAPI router and Pydantic transport schemas.
- `tasks.py` — thin sync Celery task wrappers calling `asyncio.run(...)` with per-task `NullPool` engines.
- `__init__.py` — public module boundary; other modules import only from here.

`app/composition.py` is the composition root constructing concrete implementations from validated `Settings`.

## Enforcement

- **Python (`import-linter`):** enforces layer ordering (`composition` → `api | infrastructure | workers` → `modules` → `shared`) and `core/` purity.
- **TypeScript (`dependency-cruiser`):** enforces that `src/features/<name>/*` imports only from itself, `src/components/ui/*`, and `src/lib/*`, with zero circular dependencies.
- **API Contract:** FastAPI OpenAPI schema is exported and verified against `apps/web/src/lib/api/schema.d.ts` in CI.

See [docs/adr/](docs/adr/) for recorded architectural decisions.
