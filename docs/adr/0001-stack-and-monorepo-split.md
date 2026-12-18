# ADR 0001: Monorepo Stack Split (Next.js + FastAPI + Celery)

- **Status:** Accepted
- **Date:** 2026-12-18

## Context
DomainRadar needs fast SEO-friendly SSR pages (Next.js App Router) alongside async I/O-heavy domain verification, LLM scoring, scheduled discovery pipelines, and data processing in Python (FastAPI + Celery).

## Decision
Use a single monorepo (`apps/web` for Next.js + `pnpm`, `apps/api` for FastAPI + Celery + `uv`) backed by PostgreSQL (`pg_trgm`) and split Redis instances.

## Consequences
- Clean separation between UI rendering and Python domain/AI/worker pipelines.
- Shared HTTP contract maintained via FastAPI OpenAPI schema → `openapi-typescript` drift checks in CI.
