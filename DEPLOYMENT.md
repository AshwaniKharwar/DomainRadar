# Deployment Guide

## Local / Docker Compose

Local development uses `docker-compose.yml` with Caddy (`infra/caddy/Caddyfile`) serving both Next.js and FastAPI under a single origin (`http://localhost`).

Services:
- `postgres`: PostgreSQL 16 with `pg_trgm`
- `redis-broker`: Redis with `maxmemory-policy noeviction`
- `redis-cache`: Redis with `maxmemory-policy allkeys-lru`
- `migrate`: one-off Alembic migration runner (`alembic upgrade head`)
- `api`, `worker`, `beat`, `flower` (profile `ops`): shared Python multi-stage image
- `web`: Next.js standalone production/dev server
- `proxy`: Caddy single-origin reverse proxy

## Production Target (AWS ECS/Fargate + ALB)

Production runs on **AWS ECS/Fargate** behind an **Application Load Balancer (ALB)**:

- **ALB Path Routing (Single Origin):**
  - `/api/v1/*` and `/go/*` → FastAPI ECS service target group
  - `/*` → Next.js ECS service target group
  - Next.js SSR (`API_INTERNAL_URL`) calls FastAPI over internal service discovery / private ALB listener.
- **Managed Stateful Services:**
  - Amazon RDS for PostgreSQL (with `pg_trgm` enabled via Alembic baseline migration)
  - Amazon ElastiCache Redis: separate replication groups/clusters for broker (`noeviction`) and cache (`allkeys-lru`).
- **Migrations & Beat:**
  - Run `alembic upgrade head` as a one-off ECS RunTask before deploying new API/worker task definitions (never at API container startup).
  - Run exactly **one** Celery Beat task (`desiredCount = 1`) backed by PostgreSQL (`sqlalchemy-celery-beat`).
- **Demo Mode Guard:**
  - Setting `ENVIRONMENT=production` with `APP_MODE=demo` refuses startup unless `ALLOW_DEMO_IN_PROD=true` is explicitly set.

*(Detailed ECS/ALB, backup/restore, SPF/DKIM/DMARC, and security checklists will be finalized in M5.)*
