"""Typed application errors mapped to stable HTTP status codes and error envelopes."""

from typing import Any


class AppError(Exception):
    """Base error with stable machine-readable code and HTTP status."""

    code: str = "INTERNAL_ERROR"
    status_code: int = 500

    def __init__(
        self,
        message: str,
        *,
        code: str | None = None,
        status_code: int | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        if code is not None:
            self.code = code
        if status_code is not None:
            self.status_code = status_code
        self.details = details


class ValidationError(AppError):
    code = "VALIDATION_ERROR"
    status_code = 422


class DomainNotFoundError(AppError):
    code = "DOMAIN_NOT_FOUND"
    status_code = 404


class UnauthorizedError(AppError):
    code = "UNAUTHORIZED"
    status_code = 401


class ForbiddenError(AppError):
    code = "FORBIDDEN"
    status_code = 403


class QuotaExceededError(AppError):
    code = "QUOTA_EXCEEDED"
    status_code = 429


class ProviderRateLimitError(AppError):
    code = "PROVIDER_RATE_LIMITED"
    status_code = 429


class ProviderUnavailableError(AppError):
    code = "PROVIDER_UNAVAILABLE"
    status_code = 503


class ExternalServiceError(AppError):
    code = "EXTERNAL_SERVICE_ERROR"
    status_code = 502
