"""Fix audit_events engagement file link column.

Revision ID: 014_fix_audit_events_file_id
Revises: 013_fix_audit_events_schema
Create Date: 2026-06-21
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "014_fix_audit_events_file_id"
down_revision = "013_fix_audit_events_schema"
branch_labels = None
depends_on = None


def _column_names(inspector, table_name: str) -> set[str]:
    return {column["name"] for column in inspector.get_columns(table_name)}


def _index_names(inspector, table_name: str) -> set[str]:
    return {index["name"] for index in inspector.get_indexes(table_name)}


def _foreign_key_names(inspector, table_name: str) -> set[str]:
    return {fk["name"] for fk in inspector.get_foreign_keys(table_name)}


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    columns = _column_names(inspector, "audit_events")

    if "engagement_file_id" not in columns:
        op.add_column(
            "audit_events",
            sa.Column("engagement_file_id", sa.Integer(), nullable=True),
        )

    inspector = sa.inspect(bind)
    indexes = _index_names(inspector, "audit_events")
    foreign_keys = _foreign_key_names(inspector, "audit_events")

    if "ix_audit_events_engagement_file_id" not in indexes:
        op.create_index(
            "ix_audit_events_engagement_file_id",
            "audit_events",
            ["engagement_file_id"],
            unique=False,
        )

    if "fk_audit_events_engagement_file_id_engagement_files" not in foreign_keys:
        op.create_foreign_key(
            "fk_audit_events_engagement_file_id_engagement_files",
            "audit_events",
            "engagement_files",
            ["engagement_file_id"],
            ["id"],
        )


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    columns = _column_names(inspector, "audit_events")
    indexes = _index_names(inspector, "audit_events")
    foreign_keys = _foreign_key_names(inspector, "audit_events")

    if "fk_audit_events_engagement_file_id_engagement_files" in foreign_keys:
        op.drop_constraint(
            "fk_audit_events_engagement_file_id_engagement_files",
            "audit_events",
            type_="foreignkey",
        )

    if "ix_audit_events_engagement_file_id" in indexes:
        op.drop_index("ix_audit_events_engagement_file_id", table_name="audit_events")

    if "engagement_file_id" in columns:
        op.drop_column("audit_events", "engagement_file_id")
