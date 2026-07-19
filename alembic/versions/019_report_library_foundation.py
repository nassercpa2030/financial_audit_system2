"""Add report library foundation.

Revision ID: 019_report_library_foundation
Revises: 018_relax_cls_mem_legacy
Create Date: 2026-06-23
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "019_report_library_foundation"
down_revision = "018_relax_cls_mem_legacy"
branch_labels = None
depends_on = None


def _table_exists(inspector, table_name: str) -> bool:
    return table_name in inspector.get_table_names()


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    if not _table_exists(inspector, "report_library_items"):
        op.create_table(
            "report_library_items",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("organization_id", sa.Integer(), sa.ForeignKey("organizations.id"), nullable=True, index=True),
            sa.Column("template_code", sa.String(length=100), nullable=False, server_default="company_financial_statements_ar_two_years"),
            sa.Column("item_type", sa.String(length=50), nullable=False),
            sa.Column("section_code", sa.String(length=100), nullable=False),
            sa.Column("code", sa.String(length=120), nullable=False),
            sa.Column("title_ar", sa.String(length=255), nullable=False),
            sa.Column("body_ar", sa.Text(), nullable=True),
            sa.Column("is_default", sa.Boolean(), nullable=False, server_default=sa.text("false")),
            sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
            sa.Column("display_order", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
            sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
            sa.UniqueConstraint("organization_id", "template_code", "item_type", "code", name="uq_report_library_item_scope_code"),
        )
        op.create_index("ix_report_library_items_type_section", "report_library_items", ["item_type", "section_code"])

    if not _table_exists(inspector, "engagement_report_settings"):
        op.create_table(
            "engagement_report_settings",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("file_id", sa.Integer(), sa.ForeignKey("engagement_files.id"), nullable=False, index=True),
            sa.Column("template_code", sa.String(length=100), nullable=False, server_default="company_financial_statements_ar_two_years"),
            sa.Column("opinion_code", sa.String(length=120), nullable=True),
            sa.Column("opinion_basis_code", sa.String(length=120), nullable=True),
            sa.Column("selected_policy_codes_json", sa.Text(), nullable=True),
            sa.Column("selected_note_codes_json", sa.Text(), nullable=True),
            sa.Column("custom_overrides_json", sa.Text(), nullable=True),
            sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
            sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
            sa.UniqueConstraint("file_id", name="uq_engagement_report_settings_file"),
        )


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    if _table_exists(inspector, "engagement_report_settings"):
        op.drop_table("engagement_report_settings")

    if _table_exists(inspector, "report_library_items"):
        op.drop_index("ix_report_library_items_type_section", table_name="report_library_items")
        op.drop_table("report_library_items")
