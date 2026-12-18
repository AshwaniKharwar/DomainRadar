# ADR 0006: Keyset Pagination for Feeds

- **Status:** Accepted
- **Date:** 2026-12-18

## Context
Offset pagination degrades on large sorted discovery feeds and drifts when new verified domains are inserted or demoted.

## Decision
Use keyset (cursor) pagination with deterministic tie-breakers (e.g. `(sort_column, domain_id)`) and matching composite indexes for all feed sort orders.

## Consequences
- Consistent O(log N) page performance and stable traversal across concurrent updates.
