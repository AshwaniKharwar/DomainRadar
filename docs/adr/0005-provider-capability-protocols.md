# ADR 0005: Capability-Specific Provider Protocols

- **Status:** Accepted
- **Date:** 2026-12-18

## Context
Registrars, trend feeds, and AI providers vary widely in supported operations (e.g. bulk availability vs single check, transfer pricing vs registration only).

## Decision
Define small, interface-segregated `typing.Protocol` interfaces (`AvailabilityProvider`, `BulkAvailabilityProvider`, `PricingProvider`, `TransferPricingProvider`, `AffiliateLinkBuilder`, `TrendProvider`, `LLMClient`, `NotificationChannel`). Each adapter implements only what it genuinely supports, declared in the composition registry.

## Consequences
- Adapters never raise `NotImplementedError` or fabricate missing fields.
- Shared contract tests run cleanly against each adapter's declared capabilities.
