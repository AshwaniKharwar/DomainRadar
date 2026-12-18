"""Consistent JSON error envelope handlers for FastAPI."""

from typing import Any

import structlog
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.infrastructure.logging import correlation_id_var
from app.shared.errors import AppError

logger = structlog.get_logger(__name__)


class ErrorDetail(BaseModel):
    code: str
    message: str
    details: dict[str, Any] | list[Any] | None = None
    correlation_id: str | None = None


class ErrorEnvelope(BaseModel):
    error: ErrorDetail


def _build_envelope(
    request: Request,
    *,
    code: str,
    message: str,
    details: dict[str, Any] | list[Any] | None = None,
) -> dict[str, Any]:
    cid = getattr(request.state, "correlation_id", None) or correlation_id_var.get()
    return ErrorEnvelope(
        error=ErrorDetail(
            code=code,
            message=message,
            details=details,
            correlation_id=cid,
        )
    ).model_dump()


def register_error_handlers(app: FastAPI) -> None:
    """Register global exception handlers producing ErrorEnvelope responses."""

    @app.exception_handler(AppError)
    async def handle_app_error(request: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content=_build_envelope(
                request,
                code=exc.code,
                message=exc.message,
                details=exc.details,
            ),
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content=_build_envelope(
                request,
                code="VALIDATION_ERROR",
                message="Request validation failed.",
                details=list(exc.errors()),
            ),
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(request: Request, exc: Exception) -> JSONResponse:
        logger.exception("http.unhandled_exception", exc_info=exc)
        return JSONResponse(
            status_code=500,
            content=_build_envelope(
                request,
                code="INTERNAL_ERROR",
                message="An unexpected error occurred.",
            ),
        )
