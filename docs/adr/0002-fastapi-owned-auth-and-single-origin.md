# ADR 0002: FastAPI-Owned Auth and Single-Origin Routing

- **Status:** Accepted
- **Date:** 2026-12-18

## Context
Browser-based session cookies across separate origins create CORS, SameSite, and token leakage complexity, while Auth.js/NextAuth splits authorization logic away from the backend API.

## Decision
FastAPI owns authentication (Authlib Google OAuth, httpOnly/Secure/SameSite=Lax session cookies, Origin + CSRF verification). Serve Next.js and FastAPI under a single origin using Caddy in local Docker Compose and AWS ALB path routing (`/api/v1/*`, `/go/*` → FastAPI; `/*` → Next.js) in production. Next.js Server Components forward cookies to FastAPI over `API_INTERNAL_URL`.

## Consequences
- Eliminates browser CORS and cross-site cookie issues.
- Single authoritative authorization layer in FastAPI.
