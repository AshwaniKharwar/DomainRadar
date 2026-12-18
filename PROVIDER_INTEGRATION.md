# Provider Integration Guide

Before building any live registrar, FX, trend, or auction adapter:

1. Create `docs/providers/<provider>/README.md` containing:
   - Official documentation links
   - Authentication scheme
   - Rate limits and concurrency constraints
   - Available fields and TLD coverage
   - Commercial / redistribution / caching terms
   - Affiliate program, network, and verified link template
   - Sandbox availability
2. Implement only the capability `Protocol`s the provider genuinely supports (`AvailabilityProvider`, `BulkAvailabilityProvider`, `PricingProvider`, `TransferPricingProvider`, `AffiliateLinkBuilder`, `TrendProvider`, `LLMClient`, `NotificationChannel`).
3. Never invent endpoints, fields, rate limits, or affiliate parameters. Validate every external payload at the adapter boundary with Pydantic.
4. Route all HTTP calls through the resilient HTTP client wrapper (host allowlist SSRF guard, explicit timeout, bounded jittered retry, circuit breaker, normalized error mapping).
5. Ship mock fixtures and verify the adapter against the shared parametrized contract test suite (`respx`).
