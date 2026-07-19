"""Fix audit_events current model fields.

Revision ID: 015_fix_audit_events_fields
Revises: 014_fix_audit_events_file_id
Create Date: 2026-06-21
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "015_fix_audit_events_fields"
down_revision = "014_fix_audit_events_file_id"
branch_labels = None
depends_on = None


def _column_names(inspector, table_name: str) -> set[str]:
    return {column["name"] for column in inspector.get_columns(table_name)}


def _index_names(inspector, table_name: str) -> set[str]:
    return {index["name"] for index in inspector.get_indexes(table_name)}


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    columns = _column_names(inspector, "audit_events")

    if "area_key" not in columns:
        op.add_column(
            "audit_events",
            sa.Column("area_key", sa.String(length=50), nullable=True),
        )

    if "action_key" not in columns:
        op.add_column(
            "audit_events",
            sa.Column("action_key", sa.String(length=100), nullable=True),
        )

    if "summary" not in columns:
        op.add_column(
            "audit_events",
            sa.Column("summary", sa.String(length=255), nullable=True),
        )

    if "details_json" not in columns:
        op.add_column(
            "audit_events",
            sa.Column("details_json", sa.Text(), nullable=True),
        )

    if "request_method" not in columns:
        op.add_column(
            "audit_events",
            sa.Column("request_method", sa.String(length=10), nullable=True),
        )

    if "request_path" not in columns:
        op.add_column(
            "audit_events",
            sa.Column("request_path", sa.String(length=255), nullable=True),
        )

    inspector = sa.inspect(bind)
    indexes = _index_names(inspector, "audit_events")

    if "ix_audit_events_area_key" not in indexes:
        op.create_index(
            "ix_audit_events_area_key",
            "audit_events",
            ["area_key"],
            unique=False,
        )

    if "ix_audit_events_action_key" not in indexes:
        op.create_index(
            "ix_audit_events_action_key",
            "audit_events",
            ["action_key"],
            unique=False,
        )


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    columns = _column_names(inspector, "audit_events")
    indexes = _index_names(inspector, "audit_events")

    if "ix_audit_events_action_key" in indexes:
        op.drop_index("ix_audit_events_action_key", table_name="audit_events")

    if "ix_audit_events_area_key" in indexes:
        op.drop_index("ix_audit_events_area_key", table_name="audit_events")

    if "request_path" in columns:
        op.drop_column("audit_events", "request_path")

    if "request_method" in columns:
        op.drop_column("audit_events", "request_method")

    if "details_json" in columns:
        op.drop_column("audit_events", "details_json")

    if "summary" in columns:
        op.drop_column("audit_events", "summary")

    if "action_key" in columns:
        op.drop_column("audit_events", "action_key")

    if "area_key" in columns:
        op.drop_column("audit_events", "area_key")
