# Contributing

## Prerequisites

- `uv` (Python 3.12 toolchain)
- Node.js 22+ and `pnpm` 10+
- Docker & Docker Compose

## Setup

```bash
cp .env.example .env
cd apps/api && uv sync --frozen
cd ../.. && pnpm install --frozen-lockfile
```

## Quality Checks

Run the full verification suite before opening a PR:

```bash
make check
```

## Conventions

- Keep route handlers and Celery tasks thin; put business logic in `modules/<feature>/core/`.
- Regenerate the TypeScript OpenAPI client via `make gen-client` whenever FastAPI routes or schemas change.
- Never commit secrets or fabricate provider/domain data.
