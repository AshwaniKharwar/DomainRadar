# ADR 0003: Celery with Split Redis and DB-Backed Beat

- **Status:** Accepted
- **Date:** 2026-12-18

## Context
Background jobs (registrar syncs, discovery pipelines, notification sweeps) require reliable queuing, isolated cache eviction policies, and persistent dynamic schedules.

## Decision
Use Celery with two Redis instances—`redis-broker` (`noeviction`) and `redis-cache` (`allkeys-lru`)—and a PostgreSQL-backed Beat scheduler (`sqlalchemy-celery-beat`, single Beat instance). Tasks are sync wrappers calling `asyncio.run(...)` with per-task `NullPool` async engines. Far-future reminders are stored as `due_at` rows and swept every minute instead of Redis `eta`/`countdown`.

## Consequences
- Cache eviction never drops queued jobs.
- Forked Celery workers never share asyncpg event loops or connection pools.
