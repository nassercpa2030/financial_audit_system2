"""Relax legacy trial_balance_versions columns.

Revision ID: 016_relax_tb_legacy_cols
Revises: 015_fix_audit_events_fields
Create Date: 2026-06-21
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "016_relax_tb_legacy_cols"
down_revision = "015_fix_audit_events_fields"
branch_labels = None
depends_on = None


def _column_map(inspector, table_name: str) -> dict[str, dict]:
    return {column["name"]: column for column in inspector.get_columns(table_name)}


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    columns = _column_map(inspector, "trial_balance_versions")

    if "version_type" in columns:
        op.execute(
            "UPDATE trial_balance_versions "
            "SET version_type = 'uploaded' "
            "WHERE version_type IS NULL"
        )
        op.alter_column(
            "trial_balance_versions",
            "version_type",
            existing_type=sa.String(length=50),
            nullable=True,
            server_default="uploaded",
        )

    if "created_by_user_id" in columns:
        op.alter_column(
            "trial_balance_versions",
            "created_by_user_id",
            existing_type=sa.Integer(),
            nullable=True,
        )


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    columns = _column_map(inspector, "trial_balance_versions")

    if "created_by_user_id" in columns:
        op.alter_column(
            "trial_balance_versions",
            "created_by_user_id",
            existing_type=sa.Integer(),
            nullable=False,
        )

    if "version_type" in columns:
        op.execute(
            "UPDATE trial_balance_versions "
            "SET version_type = 'uploaded' "
            "WHERE version_type IS NULL"
        )
        op.alter_column(
            "trial_balance_versions",
            "version_type",
            existing_type=sa.String(length=50),
            nullable=False,
            server_default=None,
        )
