"""Shared domain-independent primitives and error types."""

from app.shared.errors import (
    AppError,
    DomainNotFoundError,
    ExternalServiceError,
    ForbiddenError,
    ProviderRateLimitError,
    ProviderUnavailableError,
    QuotaExceededError,
    UnauthorizedError,
    ValidationError,
)

__all__ = [
    "AppError",
    "DomainNotFoundError",
    "ExternalServiceError",
    "ForbiddenError",
    "ProviderRateLimitError",
    "ProviderUnavailableError",
    "QuotaExceededError",
    "UnauthorizedError",
    "ValidationError",
]
