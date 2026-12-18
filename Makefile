.PHONY: dev up down migrate gen-client check-client-drift lint typecheck arch-check test build check

SHELL := /bin/zsh

up:
	docker compose up -d --build

down:
	docker compose down

dev: up

migrate:
	cd apps/api && uv run alembic upgrade head

seed-demo:
	cd apps/api && uv run python -m app.cli seed-demo

gen-client:
	cd apps/api && uv run python -m app.cli export-openapi --out ../web/src/lib/api/openapi.json
	pnpm --filter web exec openapi-typescript src/lib/api/openapi.json -o src/lib/api/schema.d.ts
	pnpm --filter web exec prettier --write src/lib/api/openapi.json src/lib/api/schema.d.ts

check-client-drift:
	cd apps/api && uv run python -m app.cli export-openapi --out /tmp/domainradar-openapi.json
	pnpm --filter web exec openapi-typescript /tmp/domainradar-openapi.json -o /tmp/domainradar-schema.d.ts
	pnpm --filter web exec prettier --write /tmp/domainradar-schema.d.ts
	diff -u apps/web/src/lib/api/schema.d.ts /tmp/domainradar-schema.d.ts

lint:
	cd apps/api && uv run ruff check . && uv run ruff format --check .
	pnpm --filter web lint
	pnpm --filter web exec prettier --check .

typecheck:
	cd apps/api && uv run mypy app tests
	pnpm --filter web exec tsc --noEmit

arch-check:
	cd apps/api && uv run lint-imports
	pnpm --filter web run arch-check

test:
	cd apps/api && uv run pytest
	pnpm --filter web test

build:
	pnpm --filter web build

check: lint typecheck arch-check check-client-drift test build
