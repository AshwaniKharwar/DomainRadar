"""SQLAlchemy ORM models for domains, extensions, industries, keywords, and availability."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal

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
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.db import Base


class ExtensionModel(Base):
    __tablename__ = "extensions"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    tld: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    label: Mapped[str] = mapped_column(String(64), nullable=False)
    category: Mapped[str] = mapped_column(String(32), nullable=False)
    min_years: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    quality_score: Mapped[int] = mapped_column(Integer, nullable=False, default=70)
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class IndustryModel(Base):
    __tablename__ = "industries"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    slug: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    related_slugs: Mapped[list[str]] = mapped_column(JSONB, nullable=False, default=list)
    min_index_domains: Mapped[int] = mapped_column(Integer, nullable=False, default=10)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class DomainModel(Base):
    __tablename__ = "domains"
    __table_args__ = (
        CheckConstraint(
            "availability_status IN ('available', 'taken', 'premium', 'unknown', 'unverified')",
            name="availability_status_valid",
        ),
        Index(
            "ix_domains_name_trgm",
            "name",
            postgresql_using="gin",
            postgresql_ops={"name": "gin_trgm_ops"},
        ),
        Index("ix_domains_tld", "tld"),
        Index("ix_domains_checked_at", "availability_checked_at"),
        Index("ix_domains_keyset_score", "availability_status", "is_premium", "score_total", "id"),
        Index(
            "ix_domains_keyset_reg_price",
            "availability_status",
            "is_premium",
            "best_reg_price_usd",
            "id",
        ),
        Index(
            "ix_domains_keyset_renew_price",
            "availability_status",
            "is_premium",
            "best_renew_price_usd",
            "id",
        ),
        Index(
            "ix_domains_keyset_3yr_price",
            "availability_status",
            "is_premium",
            "best_three_year_cost_usd",
            "id",
        ),
        Index("ix_domains_keyset_length", "availability_status", "is_premium", "length", "id"),
        Index("ix_domains_keyset_recent", "availability_status", "is_premium", "created_at", "id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    sld: Mapped[str] = mapped_column(String(128), nullable=False)
    tld: Mapped[str] = mapped_column(String(32), nullable=False)
    length: Mapped[int] = mapped_column(Integer, nullable=False)
    word_count: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    has_numbers: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    has_hyphens: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_featured: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_hidden: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    pronunciation_guide: Mapped[str | None] = mapped_column(String(255), nullable=True)
    use_cases: Mapped[list[str]] = mapped_column(JSONB, nullable=False, default=list)

    availability_status: Mapped[str] = mapped_column(
        String(16), nullable=False, default="unverified"
    )
    availability_checked_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    availability_source: Mapped[str | None] = mapped_column(String(64), nullable=True)

    score_total: Mapped[int | None] = mapped_column(Integer, nullable=True)
    best_reg_price_usd: Mapped[Decimal | None] = mapped_column(Numeric(12, 4), nullable=True)
    best_renew_price_usd: Mapped[Decimal | None] = mapped_column(Numeric(12, 4), nullable=True)
    best_three_year_cost_usd: Mapped[Decimal | None] = mapped_column(Numeric(12, 4), nullable=True)
    cheapest_registrar_slug: Mapped[str | None] = mapped_column(String(64), nullable=True)
    cheapest_registrar_name: Mapped[str | None] = mapped_column(String(128), nullable=True)

    is_premium: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_demo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class DomainIndustryModel(Base):
    __tablename__ = "domain_industries"
    __table_args__ = (Index("ix_domain_industries_industry_id", "industry_id"),)

    domain_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("domains.id", ondelete="CASCADE"), primary_key=True
    )
    industry_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("industries.id", ondelete="CASCADE"), primary_key=True
    )


class KeywordModel(Base):
    __tablename__ = "keywords"
    __table_args__ = (
        Index("ix_keywords_industry_id", "industry_id"),
        Index("ix_keywords_domain_id", "domain_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    keyword: Mapped[str] = mapped_column(String(128), nullable=False)
    industry_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("industries.id", ondelete="CASCADE"), nullable=True
    )
    domain_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("domains.id", ondelete="CASCADE"), nullable=True
    )
    source: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class DomainAvailabilityModel(Base):
    __tablename__ = "domain_availability"
    __table_args__ = (
        CheckConstraint(
            "status IN ('available', 'taken', 'premium', 'unknown', 'unverified')",
            name="status_valid",
        ),
        Index("ix_domain_availability_checked_at", "checked_at"),
    )

    domain_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("domains.id", ondelete="CASCADE"), primary_key=True
    )
    status: Mapped[str] = mapped_column(String(16), nullable=False)
    source: Mapped[str] = mapped_column(String(64), nullable=False)
    checked_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class DomainAvailabilityCheckModel(Base):
    __tablename__ = "domain_availability_checks"
    __table_args__ = (
        CheckConstraint(
            "status IN ('available', 'taken', 'premium', 'unknown', 'unverified')",
            name="status_valid",
        ),
        Index("ix_domain_avail_checks_domain_checked", "domain_id", "checked_at"),
        Index("ix_domain_avail_checks_checked_at", "checked_at"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    domain_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("domains.id", ondelete="CASCADE"), nullable=False
    )
    status: Mapped[str] = mapped_column(String(16), nullable=False)
    source: Mapped[str] = mapped_column(String(64), nullable=False)
    checked_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
