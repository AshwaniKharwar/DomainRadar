# DomainRadar

AI-powered **Domain Discovery and Price Comparison** platform. Free for users, monetized via transparent registrar affiliate links. Branding is configurable via environment variables (`APP_NAME`, `NEXT_PUBLIC_APP_NAME`).

## Tech Stack

- **Frontend (`apps/web`):** Next.js (App Router), strict TypeScript, Tailwind CSS, Lucide icons, Geist font, `openapi-typescript` + `openapi-fetch`, `dependency-cruiser`.
- **Backend (`apps/api`):** Python 3.12+, FastAPI, Pydantic v2, SQLAlchemy 2.0 (async + `asyncpg`), Alembic (`pg_trgm`), Celery + PostgreSQL DB-backed Beat (`sqlalchemy-celery-beat`) + Flower, split Redis (`redis-broker` and `redis-cache`), `structlog`, `import-linter`.
- **Proxy:** Caddy (local Docker Compose single-origin routing `/api/v1/*` and `/go/*` → FastAPI, `/*` → Next.js); AWS ECS/Fargate + ALB in production.

## Quick Start (Local Stack)

1. Copy `.env.example` to `.env`.
2. Start the stack:
   ```bash
   docker compose up -d --build
   ```
3. Verify health and UI through Caddy (`http://localhost`):
   - Web UI: `http://localhost/`
   - API health: `http://localhost/healthz`
   - API readiness: `http://localhost/readyz`
   - API metadata: `http://localhost/api/v1/meta`

## Development Commands

See [Makefile](Makefile) and [CONTRIBUTING.md](CONTRIBUTING.md):

- `make check` — run backend & frontend lint, formatting, typecheck, architecture boundaries, OpenAPI drift check, tests, and build.
- `make gen-client` — regenerate `apps/web/src/lib/api/schema.d.ts` from FastAPI's OpenAPI schema.
