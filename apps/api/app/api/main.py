"""FastAPI application entrypoint."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI

from app.api.error_handlers import register_error_handlers
from app.api.health import router as health_router
from app.api.meta import router as meta_router
from app.api.middleware import CorrelationIdMiddleware
from app.composition import build_container
from app.infrastructure.logging import configure_logging
from app.infrastructure.settings import Settings, get_settings
from app.modules.domains.api import router as domains_router
from app.modules.pricing.api import router as pricing_router

logger = structlog.get_logger(__name__)


def create_app(settings: Settings | None = None) -> FastAPI:
    """Build and configure the FastAPI application."""
    resolved_settings = settings or get_settings()
    configure_logging(resolved_settings.LOG_LEVEL)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        container = build_container(resolved_settings)
        app.state.container = container
        logger.info(
            "api.startup",
            app_name=resolved_settings.APP_NAME,
            app_mode=resolved_settings.APP_MODE,
            environment=resolved_settings.ENVIRONMENT,
        )
        try:
            yield
        finally:
            await container.close()
            logger.info("api.shutdown")

    is_prod = resolved_settings.ENVIRONMENT == "production"
    app = FastAPI(
        title=f"{resolved_settings.APP_NAME} API",
        version="0.1.0",
        openapi_url=None if is_prod else "/api/v1/openapi.json",
        docs_url=None if is_prod else "/api/v1/docs",
        redoc_url=None,
        lifespan=lifespan,
    )

    app.add_middleware(CorrelationIdMiddleware)
    register_error_handlers(app)
    app.include_router(health_router)
    app.include_router(meta_router)
    app.include_router(domains_router)
    app.include_router(pricing_router)

    return app


app = create_app()
