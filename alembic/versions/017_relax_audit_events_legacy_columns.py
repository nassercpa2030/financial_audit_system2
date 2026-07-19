"""Relax legacy audit_events columns.

Revision ID: 017_relax_audit_legacy_cols
Revises: 016_relax_tb_legacy_cols
Create Date: 2026-06-21
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "017_relax_audit_legacy_cols"
down_revision = "016_relax_tb_legacy_cols"
branch_labels = None
depends_on = None


def _column_map(inspector, table_name: str) -> dict[str, dict]:
    return {column["name"]: column for column in inspector.get_columns(table_name)}


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    columns = _column_map(inspector, "audit_events")

    legacy_string_columns = {
        "entity_type": sa.String(length=100),
        "action": sa.String(length=100),
        "action_description": sa.String(length=255),
        "ip_address": sa.String(length=50),
        "user_agent": sa.String(length=255),
        "session_id": sa.String(length=100),
        "request_id": sa.String(length=100),
    }

    for column_name, column_type in legacy_string_columns.items():
        if column_name in columns:
            op.alter_column(
                "audit_events",
                column_name,
                existing_type=column_type,
                nullable=True,
            )

    legacy_integer_columns = {
        "entity_id": sa.Integer(),
    }

    for column_name, column_type in legacy_integer_columns.items():
        if column_name in columns:
            op.alter_column(
                "audit_events",
                column_name,
                existing_type=column_type,
                nullable=True,
            )

    legacy_text_columns = {
        "old_values": sa.Text(),
        "new_values": sa.Text(),
        "changed_fields": sa.Text(),
    }

    for column_name, column_type in legacy_text_columns.items():
        if column_name in columns:
            op.alter_column(
                "audit_events",
                column_name,
                existing_type=column_type,
                nullable=True,
            )


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    columns = _column_map(inspector, "audit_events")

    if "entity_type" in columns:
        op.execute(
            "UPDATE audit_events "
            "SET entity_type = COALESCE(entity_type, area_key, 'system') "
            "WHERE entity_type IS NULL"
        )
        op.alter_column(
            "audit_events",
            "entity_type",
            existing_type=sa.String(length=100),
            nullable=False,
        )

    if "action" in columns:
        op.execute(
            "UPDATE audit_events "
            "SET action = COALESCE(action, action_key, 'update') "
            "WHERE action IS NULL"
        )
        op.alter_column(
            "audit_events",
            "action",
            existing_type=sa.String(length=100),
            nullable=False,
        )
