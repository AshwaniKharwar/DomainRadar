# Operating Rules for Agents (`AGENTS.md`)

This repository implements **DomainRadar** as a lean modular monolith (`apps/web` + `apps/api`).

## Non-Negotiable Principles

1. **Milestone Gates:** Build strictly in milestones (`docs/gates/M<n>.md`). Do not start milestone `N+1` without explicit human approval of gate `N`.
2. **Never Fabricate Data or Provider Facts:** Provider APIs, affiliate parameters, rate limits, and pricing come only from `docs/providers/` or verified official docs. Never display fake stats, availability, prices, or trends.
3. **Demo Mode Isolation:** `APP_MODE=demo` is always labeled `"Demo data"` in the UI. `APP_MODE=live` must never fall back to demo adapters (enforced in `app/composition.py`). Production refuses `APP_MODE=demo` unless `ALLOW_DEMO_IN_PROD=true`.

## Architecture Boundaries

- **Backend (`apps/api`):**
  - `app/modules/<feature>/core/` is pure Python. It must NOT import `fastapi`, `sqlalchemy`, `celery`, `redis`, `httpx`, `google.genai`, `openai`, or `app.infrastructure`.
  - Modules import other modules ONLY through `<module>/__init__.py`.
  - Route handlers (`api.py`) and Celery tasks (`tasks.py`) stay thin and delegate to `core/` services.
  - Concrete wiring lives solely in `app/composition.py`.
  - Enforced by `uv run lint-imports`.
- **Frontend (`apps/web`):**
  - `src/features/<feature>/*` may import only from its own feature folder, `src/components/ui/*`, and `src/lib/*`.
  - No circular imports anywhere under `src/`.
  - Enforced by `pnpm --filter web run arch-check` (`dependency-cruiser`).

## Standard Commands

- `make check` — run all lint, formatting, typecheck, architecture boundary, OpenAPI drift, migration, test, and build checks.
- `make gen-client` — export FastAPI OpenAPI schema and regenerate `apps/web/src/lib/api/schema.d.ts`.
- `make dev` — start local stack via Docker Compose (`postgres`, `redis-broker`, `redis-cache`, `migrate`, `api`, `worker`, `beat`, `web`, `proxy`).
