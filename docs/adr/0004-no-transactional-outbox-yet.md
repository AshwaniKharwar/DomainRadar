# ADR 0004: Post-Commit Enqueue Without Transactional Outbox

- **Status:** Accepted
- **Date:** 2026-12-18

## Context
A full transactional outbox adds schema and relay complexity before any lost enqueues are observed.

## Decision
Enqueue Celery tasks only after the database transaction commits, design every task to be idempotent (upserts, unique constraints, Redis lock dedupe keys), and log execution to `job_runs`. Revisit with a new ADR only if lost enqueues are observed in practice.

## Consequences
- Leaner codebase and faster delivery in M0–M5 while preserving safety via idempotency.
