"""M1 catalog, industries, scoring, availability, registrars, pricing, and affiliates.

Revision ID: 0002_m1_catalog_and_pricing
Revises: 0001_baseline_extensions
Create Date: 2026-12-18 08:30:00.000000+00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0002_m1_catalog_and_pricing"
down_revision: str | None = "0001_baseline_extensions"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "extensions",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("tld", sa.String(length=32), nullable=False),
        sa.Column("label", sa.String(length=64), nullable=False),
        sa.Column("category", sa.String(length=32), nullable=False),
        sa.Column("min_years", sa.Integer(), nullable=False),
        sa.Column("quality_score", sa.Integer(), nullable=False),
        sa.Column("active", sa.Boolean(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_extensions")),
        sa.UniqueConstraint("tld", name=op.f("uq_extensions_tld")),
    )

    op.create_table(
        "industries",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("slug", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("related_slugs", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("min_index_domains", sa.Integer(), nullable=False),
        sa.Column("sort_order", sa.Integer(), nullable=False),
        sa.Column("active", sa.Boolean(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_industries")),
        sa.UniqueConstraint("slug", name=op.f("uq_industries_slug")),
    )

    op.create_table(
        "registrars",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("slug", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("website_url", sa.String(length=255), nullable=False),
        sa.Column("pricing_source_label", sa.String(length=64), nullable=False),
        sa.Column("supported_tlds", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("verified_features", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("active", sa.Boolean(), nullable=False),
        sa.Column("is_demo", sa.Boolean(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_registrars")),
        sa.UniqueConstraint("slug", name=op.f("uq_registrars_slug")),
    )

    op.create_table(
        "scoring_weight_sets",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("version", sa.String(length=64), nullable=False),
        sa.Column("weights", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_scoring_weight_sets")),
        sa.UniqueConstraint("version", name=op.f("uq_scoring_weight_sets_version")),
    )

    op.create_table(
        "currency_rates",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("base_currency", sa.String(length=8), nullable=False),
        sa.Column("quote_currency", sa.String(length=8), nullable=False),
        sa.Column("rate", sa.Numeric(precision=12, scale=6), nullable=False),
        sa.Column("source", sa.String(length=64), nullable=False),
        sa.Column(
            "fetched_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_currency_rates")),
        sa.UniqueConstraint("base_currency", "quote_currency", name="uq_currency_pair"),
    )

    op.create_table(
        "domains",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("sld", sa.String(length=128), nullable=False),
        sa.Column("tld", sa.String(length=32), nullable=False),
        sa.Column("length", sa.Integer(), nullable=False),
        sa.Column("word_count", sa.Integer(), nullable=False),
        sa.Column("has_numbers", sa.Boolean(), nullable=False),
        sa.Column("has_hyphens", sa.Boolean(), nullable=False),
        sa.Column("is_featured", sa.Boolean(), nullable=False),
        sa.Column("is_hidden", sa.Boolean(), nullable=False),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column("pronunciation_guide", sa.String(length=255), nullable=True),
        sa.Column("use_cases", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("availability_status", sa.String(length=16), nullable=False),
        sa.Column("availability_checked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("availability_source", sa.String(length=64), nullable=True),
        sa.Column("score_total", sa.Integer(), nullable=True),
        sa.Column("best_reg_price_usd", sa.Numeric(precision=12, scale=4), nullable=True),
        sa.Column("best_renew_price_usd", sa.Numeric(precision=12, scale=4), nullable=True),
        sa.Column("best_three_year_cost_usd", sa.Numeric(precision=12, scale=4), nullable=True),
        sa.Column("cheapest_registrar_slug", sa.String(length=64), nullable=True),
        sa.Column("cheapest_registrar_name", sa.String(length=128), nullable=True),
        sa.Column("is_premium", sa.Boolean(), nullable=False),
        sa.Column("is_demo", sa.Boolean(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "availability_status IN ('available', 'taken', 'premium', 'unknown', 'unverified')",
            name=op.f("ck_domains_availability_status_valid"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_domains")),
        sa.UniqueConstraint("name", name=op.f("uq_domains_name")),
    )
    op.create_index("ix_domains_checked_at", "domains", ["availability_checked_at"], unique=False)
    op.create_index("ix_domains_tld", "domains", ["tld"], unique=False)
    op.create_index(
        "ix_domains_name_trgm",
        "domains",
        ["name"],
        unique=False,
        postgresql_using="gin",
        postgresql_ops={"name": "gin_trgm_ops"},
    )
    op.create_index(
        "ix_domains_keyset_score",
        "domains",
        ["availability_status", "is_premium", "score_total", "id"],
        unique=False,
    )
    op.create_index(
        "ix_domains_keyset_reg_price",
        "domains",
        ["availability_status", "is_premium", "best_reg_price_usd", "id"],
        unique=False,
    )
    op.create_index(
        "ix_domains_keyset_renew_price",
        "domains",
        ["availability_status", "is_premium", "best_renew_price_usd", "id"],
        unique=False,
    )
    op.create_index(
        "ix_domains_keyset_3yr_price",
        "domains",
        ["availability_status", "is_premium", "best_three_year_cost_usd", "id"],
        unique=False,
    )
    op.create_index(
        "ix_domains_keyset_length",
        "domains",
        ["availability_status", "is_premium", "length", "id"],
        unique=False,
    )
    op.create_index(
        "ix_domains_keyset_recent",
        "domains",
        ["availability_status", "is_premium", "created_at", "id"],
        unique=False,
    )

    op.create_table(
        "affiliate_links",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("registrar_id", sa.BigInteger(), nullable=False),
        sa.Column("network", sa.String(length=64), nullable=False),
        sa.Column("affiliate_id", sa.String(length=128), nullable=False),
        sa.Column("url_template", sa.String(length=512), nullable=False),
        sa.Column("allowed_hosts", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("tracking_params", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("active", sa.Boolean(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["registrar_id"],
            ["registrars.id"],
            name=op.f("fk_affiliate_links_registrar_id_registrars"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_affiliate_links")),
        sa.UniqueConstraint("registrar_id", name=op.f("uq_affiliate_links_registrar_id")),
    )

    op.create_table(
        "registrar_prices",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("registrar_id", sa.BigInteger(), nullable=False),
        sa.Column("tld", sa.String(length=32), nullable=False),
        sa.Column("operation", sa.String(length=16), nullable=False),
        sa.Column("price", sa.Numeric(precision=12, scale=4), nullable=False),
        sa.Column("currency", sa.String(length=8), nullable=False),
        sa.Column("min_years", sa.Integer(), nullable=False),
        sa.Column("is_promo", sa.Boolean(), nullable=False),
        sa.Column("promo_note", sa.String(length=255), nullable=True),
        sa.Column("source", sa.String(length=64), nullable=False),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "operation IN ('register', 'renew', 'transfer')",
            name=op.f("ck_registrar_prices_operation_valid"),
        ),
        sa.ForeignKeyConstraint(
            ["registrar_id"],
            ["registrars.id"],
            name=op.f("fk_registrar_prices_registrar_id_registrars"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_registrar_prices")),
        sa.UniqueConstraint("registrar_id", "tld", "operation", name="uq_reg_price_tld_op"),
    )
    op.create_index(
        "ix_registrar_prices_tld_op", "registrar_prices", ["tld", "operation"], unique=False
    )

    op.create_table(
        "domain_industries",
        sa.Column("domain_id", sa.BigInteger(), nullable=False),
        sa.Column("industry_id", sa.BigInteger(), nullable=False),
        sa.ForeignKeyConstraint(
            ["domain_id"],
            ["domains.id"],
            name=op.f("fk_domain_industries_domain_id_domains"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["industry_id"],
            ["industries.id"],
            name=op.f("fk_domain_industries_industry_id_industries"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("domain_id", "industry_id", name=op.f("pk_domain_industries")),
    )
    op.create_index(
        "ix_domain_industries_industry_id", "domain_industries", ["industry_id"], unique=False
    )

    op.create_table(
        "domain_scores",
        sa.Column("domain_id", sa.BigInteger(), nullable=False),
        sa.Column("total", sa.Integer(), nullable=False),
        sa.Column("label", sa.String(length=32), nullable=False),
        sa.Column("weights_version", sa.String(length=64), nullable=False),
        sa.Column("model", sa.String(length=128), nullable=False),
        sa.Column("prompt_version", sa.String(length=64), nullable=False),
        sa.Column("trend_active", sa.Boolean(), nullable=False),
        sa.Column("factors", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column(
            "scored_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["domain_id"],
            ["domains.id"],
            name=op.f("fk_domain_scores_domain_id_domains"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("domain_id", name=op.f("pk_domain_scores")),
    )
    op.create_index(
        "ix_domain_scores_total_domain", "domain_scores", ["total", "domain_id"], unique=False
    )

    op.create_table(
        "domain_availability",
        sa.Column("domain_id", sa.BigInteger(), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column("source", sa.String(length=64), nullable=False),
        sa.Column(
            "checked_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "status IN ('available', 'taken', 'premium', 'unknown', 'unverified')",
            name=op.f("ck_domain_availability_status_valid"),
        ),
        sa.ForeignKeyConstraint(
            ["domain_id"],
            ["domains.id"],
            name=op.f("fk_domain_availability_domain_id_domains"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("domain_id", name=op.f("pk_domain_availability")),
    )
    op.create_index(
        "ix_domain_availability_checked_at", "domain_availability", ["checked_at"], unique=False
    )

    op.create_table(
        "domain_availability_checks",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("domain_id", sa.BigInteger(), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column("source", sa.String(length=64), nullable=False),
        sa.Column(
            "checked_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "status IN ('available', 'taken', 'premium', 'unknown', 'unverified')",
            name=op.f("ck_domain_availability_checks_status_valid"),
        ),
        sa.ForeignKeyConstraint(
            ["domain_id"],
            ["domains.id"],
            name=op.f("fk_domain_availability_checks_domain_id_domains"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_domain_availability_checks")),
    )
    op.create_index(
        "ix_domain_avail_checks_checked_at",
        "domain_availability_checks",
        ["checked_at"],
        unique=False,
    )
    op.create_index(
        "ix_domain_avail_checks_domain_checked",
        "domain_availability_checks",
        ["domain_id", "checked_at"],
        unique=False,
    )

    op.create_table(
        "domain_prices",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("domain_id", sa.BigInteger(), nullable=False),
        sa.Column("registrar_id", sa.BigInteger(), nullable=False),
        sa.Column("operation", sa.String(length=16), nullable=False),
        sa.Column("price", sa.Numeric(precision=12, scale=4), nullable=False),
        sa.Column("currency", sa.String(length=8), nullable=False),
        sa.Column("is_premium", sa.Boolean(), nullable=False),
        sa.Column("source", sa.String(length=64), nullable=False),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "operation IN ('register', 'renew', 'transfer')",
            name=op.f("ck_domain_prices_operation_valid"),
        ),
        sa.ForeignKeyConstraint(
            ["domain_id"],
            ["domains.id"],
            name=op.f("fk_domain_prices_domain_id_domains"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["registrar_id"],
            ["registrars.id"],
            name=op.f("fk_domain_prices_registrar_id_registrars"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_domain_prices")),
        sa.UniqueConstraint("domain_id", "registrar_id", "operation", name="uq_dom_price_reg_op"),
    )
    op.create_index("ix_domain_prices_domain_id", "domain_prices", ["domain_id"], unique=False)

    op.create_table(
        "keywords",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("keyword", sa.String(length=128), nullable=False),
        sa.Column("industry_id", sa.BigInteger(), nullable=True),
        sa.Column("domain_id", sa.BigInteger(), nullable=True),
        sa.Column("source", sa.String(length=64), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["domain_id"],
            ["domains.id"],
            name=op.f("fk_keywords_domain_id_domains"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["industry_id"],
            ["industries.id"],
            name=op.f("fk_keywords_industry_id_industries"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_keywords")),
    )
    op.create_index("ix_keywords_domain_id", "keywords", ["domain_id"], unique=False)
    op.create_index("ix_keywords_industry_id", "keywords", ["industry_id"], unique=False)

    op.create_table(
        "price_history",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("registrar_id", sa.BigInteger(), nullable=False),
        sa.Column("domain_id", sa.BigInteger(), nullable=True),
        sa.Column("tld", sa.String(length=32), nullable=False),
        sa.Column("operation", sa.String(length=16), nullable=False),
        sa.Column("price", sa.Numeric(precision=12, scale=4), nullable=False),
        sa.Column("currency", sa.String(length=8), nullable=False),
        sa.Column("source", sa.String(length=64), nullable=False),
        sa.Column("extra", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column(
            "checked_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "operation IN ('register', 'renew', 'transfer')",
            name=op.f("ck_price_history_operation_valid"),
        ),
        sa.ForeignKeyConstraint(
            ["domain_id"],
            ["domains.id"],
            name=op.f("fk_price_history_domain_id_domains"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["registrar_id"],
            ["registrars.id"],
            name=op.f("fk_price_history_registrar_id_registrars"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_price_history")),
    )
    op.create_index("ix_price_history_checked_at", "price_history", ["checked_at"], unique=False)
    op.create_index(
        "ix_price_history_tld_checked_at", "price_history", ["tld", "checked_at"], unique=False
    )


def downgrade() -> None:
    op.drop_table("price_history")
    op.drop_table("keywords")
    op.drop_table("domain_prices")
    op.drop_table("domain_availability_checks")
    op.drop_table("domain_availability")
    op.drop_table("domain_scores")
    op.drop_table("domain_industries")
    op.drop_table("registrar_prices")
    op.drop_table("affiliate_links")
    op.drop_table("domains")
    op.drop_table("currency_rates")
    op.drop_table("scoring_weight_sets")
    op.drop_table("registrars")
    op.drop_table("industries")
    op.drop_table("extensions")
