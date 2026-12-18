# API Reference

The FastAPI application (`apps/api/app/api/main.py`) is the single source of truth for the HTTP contract.

- **OpenAPI JSON:** `/api/v1/openapi.json` (in local/non-prod or via `apps/api/app/cli.py export-openapi`)
- **Interactive Docs (non-production):** `/api/v1/docs`
- **Generated TypeScript Types:** `apps/web/src/lib/api/schema.d.ts` (regenerated via `make gen-client`)

## Ops & Meta Endpoints (M0)

- `GET /healthz` — process liveness probe.
- `GET /readyz` — readiness probe verifying PostgreSQL, `redis-cache`, and `redis-broker`.
- `GET /metrics` — Prometheus metrics exposition.
- `GET /api/v1/meta` — public runtime metadata (`app_name`, `app_tagline`, `app_mode`, enabled feature flags).

## Error Envelope

All error responses return JSON with a correlation ID:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Human-readable description",
    "details": null,
    "correlation_id": "uuid-or-request-id"
  }
}
```
