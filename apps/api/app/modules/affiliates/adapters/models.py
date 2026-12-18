"""SQLAlchemy model for centralized registrar affiliate link configs."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import BigInteger, Boolean, DateTime, ForeignKey, String, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.db import Base


class AffiliateLinkModel(Base):
    __tablename__ = "affiliate_links"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    registrar_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("registrars.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    network: Mapped[str] = mapped_column(String(64), nullable=False)
    affiliate_id: Mapped[str] = mapped_column(String(128), nullable=False)
    url_template: Mapped[str] = mapped_column(String(512), nullable=False)
    allowed_hosts: Mapped[list[str]] = mapped_column(JSONB, nullable=False)
    tracking_params: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
