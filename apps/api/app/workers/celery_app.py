"""Celery application configured for split Redis broker and PostgreSQL DB-backed Beat."""

from celery import Celery

from app.infrastructure.logging import configure_logging
from app.infrastructure.settings import get_settings
from app.workers.schedules import build_default_schedules


def create_celery_app() -> Celery:
    """Construct the Celery application from validated settings."""
    settings = get_settings()
    configure_logging(settings.LOG_LEVEL)

    app = Celery("domainradar", broker=settings.REDIS_BROKER_URL)
    app.conf.update(
        timezone=settings.CELERY_TIMEZONE,
        enable_utc=True,
        task_acks_late=True,
        task_reject_on_worker_lost=True,
        worker_prefetch_multiplier=1,
        broker_transport_options={
            "visibility_timeout": settings.CELERY_BROKER_VISIBILITY_TIMEOUT_SECONDS,
        },
        beat_scheduler="sqlalchemy_celery_beat.schedulers:DatabaseScheduler",
        beat_dburi=settings.DATABASE_SYNC_URL,
        beat_schedule=build_default_schedules(),
    )

    def _ping() -> str:
        return "pong"

    app.task(name="app.workers.ping", acks_late=True)(_ping)

    return app


celery_app = create_celery_app()
