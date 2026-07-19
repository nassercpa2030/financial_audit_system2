"""Fix audit_events public code columns.

Revision ID: 013_fix_audit_events_schema
Revises: 012_fix_tech_logs_schema
Create Date: 2026-06-20
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "013_fix_audit_events_schema"
down_revision = "012_fix_tech_logs_schema"
branch_labels = None
depends_on = None


def _column_names(inspector, table_name: str) -> set[str]:
    return {column["name"] for column in inspector.get_columns(table_name)}


def _index_names(inspector, table_name: str) -> set[str]:
    return {index["name"] for index in inspector.get_indexes(table_name)}


def _unique_constraint_names(inspector, table_name: str) -> set[str]:
    return {constraint["name"] for constraint in inspector.get_unique_constraints(table_name)}


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    columns = _column_names(inspector, "audit_events")

    if "public_code" not in columns:
        op.add_column(
            "audit_events",
            sa.Column("public_code", sa.String(length=50), nullable=True),
        )

    if "file_public_code" not in columns:
        op.add_column(
            "audit_events",
            sa.Column("file_public_code", sa.String(length=50), nullable=True),
        )

    inspector = sa.inspect(bind)
    indexes = _index_names(inspector, "audit_events")
    unique_constraints = _unique_constraint_names(inspector, "audit_events")

    if "ix_audit_events_public_code" not in indexes:
        op.create_index(
            "ix_audit_events_public_code",
            "audit_events",
            ["public_code"],
            unique=False,
        )

    if "ix_audit_events_file_public_code" not in indexes:
        op.create_index(
            "ix_audit_events_file_public_code",
            "audit_events",
            ["file_public_code"],
            unique=False,
        )

    if "uq_audit_events_public_code" not in unique_constraints:
        op.create_unique_constraint(
            "uq_audit_events_public_code",
            "audit_events",
            ["public_code"],
        )


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    indexes = _index_names(inspector, "audit_events")
    unique_constraints = _unique_constraint_names(inspector, "audit_events")
    columns = _column_names(inspector, "audit_events")

    if "uq_audit_events_public_code" in unique_constraints:
        op.drop_constraint(
            "uq_audit_events_public_code",
            "audit_events",
            type_="unique",
        )

    if "ix_audit_events_file_public_code" in indexes:
        op.drop_index("ix_audit_events_file_public_code", table_name="audit_events")

    if "ix_audit_events_public_code" in indexes:
        op.drop_index("ix_audit_events_public_code", table_name="audit_events")

    if "file_public_code" in columns:
        op.drop_column("audit_events", "file_public_code")

    if "public_code" in columns:
        op.drop_column("audit_events", "public_code")
