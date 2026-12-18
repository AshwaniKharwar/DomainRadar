# ADR 0007: Explicit Demo Mode and Live Isolation

- **Status:** Accepted
- **Date:** 2026-12-18

## Context
Local development and E2E testing must work without paid credentials, while production must never mislead users with simulated availability or pricing.

## Decision
Control runtime mode explicitly via `APP_MODE=demo|live`. In `demo`, deterministic demo adapters emit `source=demo` and the UI displays a persistent `"Demo data"` indicator. In `live`, `app/composition.py` forbids registering demo adapters and startup refuses `APP_MODE=demo` in `ENVIRONMENT=production` unless `ALLOW_DEMO_IN_PROD=true`. Missing or failing live providers render `"unavailable"` / `"unverified"`.

## Consequences
- Zero silent fallback to fake data.
