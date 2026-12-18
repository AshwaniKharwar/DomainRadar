"""SQLAlchemy ORM models for registrars, TLD pricing, domain pricing, history, and FX."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.db import Base


class RegistrarModel(Base):
    __tablename__ = "registrars"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    slug: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    website_url: Mapped[str] = mapped_column(String(255), nullable=False)
    pricing_source_label: Mapped[str] = mapped_column(String(64), nullable=False)
    supported_tlds: Mapped[list[str]] = mapped_column(JSONB, nullable=False)
    verified_features: Mapped[list[str]] = mapped_column(JSONB, nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    is_demo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class RegistrarPriceModel(Base):
    __tablename__ = "registrar_prices"
    __table_args__ = (
        UniqueConstraint("registrar_id", "tld", "operation", name="uq_reg_price_tld_op"),
        CheckConstraint("operation IN ('register', 'renew', 'transfer')", name="operation_valid"),
        Index("ix_registrar_prices_tld_op", "tld", "operation"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    registrar_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("registrars.id", ondelete="CASCADE"), nullable=False
    )
    tld: Mapped[str] = mapped_column(String(32), nullable=False)
    operation: Mapped[str] = mapped_column(String(16), nullable=False)
    price: Mapped[Decimal] = mapped_column(Numeric(12, 4), nullable=False)
    currency: Mapped[str] = mapped_column(String(8), nullable=False, default="USD")
    min_years: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    is_promo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    promo_note: Mapped[str | None] = mapped_column(String(255), nullable=True)
    source: Mapped[str] = mapped_column(String(64), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class DomainPriceModel(Base):
    __tablename__ = "domain_prices"
    __table_args__ = (
        UniqueConstraint("domain_id", "registrar_id", "operation", name="uq_dom_price_reg_op"),
        CheckConstraint("operation IN ('register', 'renew', 'transfer')", name="operation_valid"),
        Index("ix_domain_prices_domain_id", "domain_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    domain_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("domains.id", ondelete="CASCADE"), nullable=False
    )
    registrar_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("registrars.id", ondelete="CASCADE"), nullable=False
    )
    operation: Mapped[str] = mapped_column(String(16), nullable=False)
    price: Mapped[Decimal] = mapped_column(Numeric(12, 4), nullable=False)
    currency: Mapped[str] = mapped_column(String(8), nullable=False, default="USD")
    is_premium: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    source: Mapped[str] = mapped_column(String(64), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class PriceHistoryModel(Base):
    __tablename__ = "price_history"
    __table_args__ = (
        CheckConstraint("operation IN ('register', 'renew', 'transfer')", name="operation_valid"),
        Index("ix_price_history_checked_at", "checked_at"),
        Index("ix_price_history_tld_checked_at", "tld", "checked_at"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    registrar_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("registrars.id", ondelete="CASCADE"), nullable=False
    )
    domain_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("domains.id", ondelete="CASCADE"), nullable=True
    )
    tld: Mapped[str] = mapped_column(String(32), nullable=False)
    operation: Mapped[str] = mapped_column(String(16), nullable=False)
    price: Mapped[Decimal] = mapped_column(Numeric(12, 4), nullable=False)
    currency: Mapped[str] = mapped_column(String(8), nullable=False, default="USD")
    source: Mapped[str] = mapped_column(String(64), nullable=False)
    extra: Mapped[dict[str, Any] | None] = mapped_column(JSONB, nullable=True)
    checked_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class CurrencyRateModel(Base):
    __tablename__ = "currency_rates"
    __table_args__ = (UniqueConstraint("base_currency", "quote_currency", name="uq_currency_pair"),)

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    base_currency: Mapped[str] = mapped_column(String(8), nullable=False)
    quote_currency: Mapped[str] = mapped_column(String(8), nullable=False)
    rate: Mapped[Decimal] = mapped_column(Numeric(12, 6), nullable=False)
    source: Mapped[str] = mapped_column(String(64), nullable=False)
    fetched_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
