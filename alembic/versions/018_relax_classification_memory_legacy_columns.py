"""Relax legacy classification memory columns.

Revision ID: 018_relax_cls_mem_legacy
Revises: 017_relax_audit_legacy_cols
Create Date: 2026-06-22
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "018_relax_cls_mem_legacy"
down_revision = "017_relax_audit_legacy_cols"
branch_labels = None
depends_on = None


def _column_map(inspector, table_name: str) -> dict[str, dict]:
    return {column["name"]: column for column in inspector.get_columns(table_name)}


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    columns = _column_map(inspector, "classification_memories")

    string_columns = {
        "account_code_pattern": sa.String(length=100),
        "classification_path": sa.String(length=500),
        "classification_level": sa.String(length=50),
        "match_method": sa.String(length=50),
    }

    for column_name, column_type in string_columns.items():
        if column_name in columns:
            op.alter_column(
                "classification_memories",
                column_name,
                existing_type=column_type,
                nullable=True,
            )

    integer_columns = {
        "schema_id": sa.Integer(),
        "created_by_user_id": sa.Integer(),
        "success_count": sa.Integer(),
    }

    for column_name, column_type in integer_columns.items():
        if column_name in columns:
            op.alter_column(
                "classification_memories",
                column_name,
                existing_type=column_type,
                nullable=True,
            )

    if "is_active" in columns:
        op.alter_column(
            "classification_memories",
            "is_active",
            existing_type=sa.Boolean(),
            nullable=True,
            server_default=sa.true(),
        )


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    columns = _column_map(inspector, "classification_memories")

    if "schema_id" in columns:
        op.execute("UPDATE classification_memories SET schema_id = 1 WHERE schema_id IS NULL")
        op.alter_column(
            "classification_memories",
            "schema_id",
            existing_type=sa.Integer(),
            nullable=False,
        )

    if "account_code_pattern" in columns:
        op.execute("UPDATE classification_memories SET account_code_pattern = '' WHERE account_code_pattern IS NULL")
        op.alter_column(
            "classification_memories",
            "account_code_pattern",
            existing_type=sa.String(length=100),
            nullable=False,
        )

    if "classification_path" in columns:
        op.execute("UPDATE classification_memories SET classification_path = '' WHERE classification_path IS NULL")
        op.alter_column(
            "classification_memories",
            "classification_path",
            existing_type=sa.String(length=500),
            nullable=False,
        )

    if "classification_level" in columns:
        op.execute("UPDATE classification_memories SET classification_level = '' WHERE classification_level IS NULL")
        op.alter_column(
            "classification_memories",
            "classification_level",
            existing_type=sa.String(length=50),
            nullable=False,
        )

    if "match_method" in columns:
        op.execute("UPDATE classification_memories SET match_method = 'manual' WHERE match_method IS NULL")
        op.alter_column(
            "classification_memories",
            "match_method",
            existing_type=sa.String(length=50),
            nullable=False,
        )

    if "success_count" in columns:
        op.execute("UPDATE classification_memories SET success_count = 0 WHERE success_count IS NULL")
        op.alter_column(
            "classification_memories",
            "success_count",
            existing_type=sa.Integer(),
            nullable=False,
        )

    if "is_active" in columns:
        op.execute("UPDATE classification_memories SET is_active = true WHERE is_active IS NULL")
        op.alter_column(
            "classification_memories",
            "is_active",
            existing_type=sa.Boolean(),
            nullable=False,
            server_default=None,
        )

    if "created_by_user_id" in columns:
        op.execute("UPDATE classification_memories SET created_by_user_id = 1 WHERE created_by_user_id IS NULL")
        op.alter_column(
            "classification_memories",
            "created_by_user_id",
            existing_type=sa.Integer(),
            nullable=False,
        )
