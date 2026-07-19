"""Fix technical_change_logs schema to match current model.

Revision ID: 012_fix_tech_logs_schema
Revises: 011_fix_prefix_registry
Create Date: 2026-05-18 15:15:00.000000
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "012_fix_tech_logs_schema"
down_revision = "011_fix_prefix_registry"
branch_labels = None
depends_on = None


def _table_exists(inspector, table_name: str) -> bool:
    return table_name in inspector.get_table_names()


def _column_names(inspector, table_name: str) -> set[str]:
    if not _table_exists(inspector, table_name):
        return set()
    return {column["name"] for column in inspector.get_columns(table_name)}


def _index_names(inspector, table_name: str) -> set[str]:
    if not _table_exists(inspector, table_name):
        return set()
    return {
        index["name"]
        for index in inspector.get_indexes(table_name)
        if index.get("name")
    }


def _unique_constraint_names(inspector, table_name: str) -> set[str]:
    if not _table_exists(inspector, table_name):
        return set()
    return {
        constraint["name"]
        for constraint in inspector.get_unique_constraints(table_name)
        if constraint.get("name")
    }


def _add_column_if_missing(inspector, table_name: str, column_name: str, column: sa.Column) -> None:
    if column_name not in _column_names(inspector, table_name):
        op.add_column(table_name, column)


def _create_index_if_missing(inspector, table_name: str, index_name: str, columns: list[str]) -> None:
    if index_name not in _index_names(inspector, table_name):
        op.create_index(index_name, table_name, columns, unique=False)


def _create_unique_constraint_if_missing(inspector, table_name: str, constraint_name: str, columns: list[str]) -> None:
    if constraint_name not in _unique_constraint_names(inspector, table_name):
        op.create_unique_constraint(constraint_name, table_name, columns)


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    if not _table_exists(inspector, "technical_change_logs"):
        op.create_table(
            "technical_change_logs",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("public_code", sa.String(length=50), nullable=True),
            sa.Column("entity_name", sa.String(length=100), nullable=False, server_default="system"),
            sa.Column("entity_id", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("entity_public_code", sa.String(length=50), nullable=True),
            sa.Column("action_key", sa.String(length=50), nullable=False, server_default="update"),
            sa.Column("field_name", sa.String(length=100), nullable=False, server_default="unknown"),
            sa.Column("old_value", sa.Text(), nullable=True),
            sa.Column("new_value", sa.Text(), nullable=True),
            sa.Column("changed_by_label", sa.String(length=150), nullable=True),
            sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
            sa.UniqueConstraint("public_code", name="uq_technical_change_logs_public_code"),
        )
        op.create_index("ix_technical_change_logs_public_code", "technical_change_logs", ["public_code"])
        op.create_index("ix_technical_change_logs_entity_name", "technical_change_logs", ["entity_name"])
        op.create_index("ix_technical_change_logs_entity_id", "technical_change_logs", ["entity_id"])
        op.create_index("ix_technical_change_logs_entity_public_code", "technical_change_logs", ["entity_public_code"])
        return

    columns = _column_names(inspector, "technical_change_logs")

    # Add current-model columns while preserving old audit columns for compatibility.
    _add_column_if_missing(
        inspector,
        "technical_change_logs",
        "entity_name",
        sa.Column("entity_name", sa.String(length=100), nullable=False, server_default="system"),
    )

    inspector = sa.inspect(bind)
    columns = _column_names(inspector, "technical_change_logs")

    if "entity_id" not in columns:
        _add_column_if_missing(
            inspector,
            "technical_change_logs",
            "entity_id",
            sa.Column("entity_id", sa.Integer(), nullable=False, server_default="0"),
        )
    else:
        op.alter_column(
            "technical_change_logs",
            "entity_id",
            existing_type=sa.Integer(),
            nullable=False,
            server_default="0",
        )

    inspector = sa.inspect(bind)

    _add_column_if_missing(
        inspector,
        "technical_change_logs",
        "entity_public_code",
        sa.Column("entity_public_code", sa.String(length=50), nullable=True),
    )
    _add_column_if_missing(
        inspector,
        "technical_change_logs",
        "action_key",
        sa.Column("action_key", sa.String(length=50), nullable=False, server_default="update"),
    )
    _add_column_if_missing(
        inspector,
        "technical_change_logs",
        "field_name",
        sa.Column("field_name", sa.String(length=100), nullable=False, server_default="unknown"),
    )
    _add_column_if_missing(
        inspector,
        "technical_change_logs",
        "old_value",
        sa.Column("old_value", sa.Text(), nullable=True),
    )
    _add_column_if_missing(
        inspector,
        "technical_change_logs",
        "new_value",
        sa.Column("new_value", sa.Text(), nullable=True),
    )
    _add_column_if_missing(
        inspector,
        "technical_change_logs",
        "changed_by_label",
        sa.Column("changed_by_label", sa.String(length=150), nullable=True),
    )

    # Backfill new columns from old columns where possible.
    bind.execute(sa.text("""
        UPDATE technical_change_logs
        SET entity_name = COALESCE(NULLIF(entity_name, ''), affected_entity, 'system')
        WHERE entity_name IS NULL OR entity_name = ''
    """))

    bind.execute(sa.text("""
        UPDATE technical_change_logs
        SET action_key = COALESCE(NULLIF(action_key, ''), change_type, 'update')
        WHERE action_key IS NULL OR action_key = ''
    """))

    bind.execute(sa.text("""
        UPDATE technical_change_logs
        SET field_name = COALESCE(NULLIF(field_name, ''), 'change')
        WHERE field_name IS NULL OR field_name = ''
    """))

    bind.execute(sa.text("""
        UPDATE technical_change_logs
        SET new_value = COALESCE(new_value, change_description, change_data)
        WHERE new_value IS NULL
    """))

    inspector = sa.inspect(bind)

    _create_index_if_missing(
        inspector,
        "technical_change_logs",
        "ix_technical_change_logs_entity_name",
        ["entity_name"],
    )
    _create_index_if_missing(
        inspector,
        "technical_change_logs",
        "ix_technical_change_logs_entity_id",
        ["entity_id"],
    )
    _create_index_if_missing(
        inspector,
        "technical_change_logs",
        "ix_technical_change_logs_entity_public_code",
        ["entity_public_code"],
    )
    _create_index_if_missing(
        inspector,
        "technical_change_logs",
        "ix_technical_change_logs_public_code",
        ["public_code"],
    )

    _create_unique_constraint_if_missing(
        inspector,
        "technical_change_logs",
        "uq_technical_change_logs_public_code",
        ["public_code"],
    )


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    if not _table_exists(inspector, "technical_change_logs"):
        return

    for index_name in (
        "ix_technical_change_logs_entity_public_code",
        "ix_technical_change_logs_entity_id",
        "ix_technical_change_logs_entity_name",
    ):
        if index_name in _index_names(inspector, "technical_change_logs"):
            op.drop_index(index_name, table_name="technical_change_logs")

    inspector = sa.inspect(bind)

    for column_name in (
        "changed_by_label",
        "new_value",
        "old_value",
        "field_name",
        "action_key",
        "entity_public_code",
        "entity_name",
    ):
        if column_name in _column_names(inspector, "technical_change_logs"):
            op.drop_column("technical_change_logs", column_name)
            inspector = sa.inspect(bind)

    # entity_id existed in the older table, so keep it.
    