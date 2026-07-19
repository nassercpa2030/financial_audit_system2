"""Fix code_prefix_registry schema to match current model.

Revision ID: 011_fix_prefix_registry
Revises: 010_fix_tb_versions_schema
Create Date: 2026-05-18 11:35:00.000000
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "011_fix_prefix_registry"
down_revision = "010_fix_tb_versions_schema"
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


def _create_index_if_missing(
    inspector,
    table_name: str,
    index_name: str,
    columns: list[str],
    unique: bool = False,
) -> None:
    if index_name not in _index_names(inspector, table_name):
        op.create_index(index_name, table_name, columns, unique=unique)


def _create_unique_constraint_if_missing(
    inspector,
    table_name: str,
    constraint_name: str,
    columns: list[str],
) -> None:
    if constraint_name not in _unique_constraint_names(inspector, table_name):
        op.create_unique_constraint(constraint_name, table_name, columns)


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    if not _table_exists(inspector, "code_prefix_registry"):
        op.create_table(
            "code_prefix_registry",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("domain_key", sa.String(length=50), nullable=False, server_default="system"),
            sa.Column("entity_name", sa.String(length=100), nullable=False),
            sa.Column("prefix", sa.String(length=10), nullable=False),
            sa.Column("description", sa.Text(), nullable=True),
            sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
            sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
            sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
            sa.UniqueConstraint("entity_name", name="uq_code_prefix_registry_entity_name"),
            sa.UniqueConstraint("prefix", name="uq_code_prefix_registry_prefix"),
        )
        op.create_index("ix_code_prefix_registry_domain_key", "code_prefix_registry", ["domain_key"])
        op.create_index("ix_code_prefix_registry_entity_name", "code_prefix_registry", ["entity_name"])
        op.create_index("ix_code_prefix_registry_prefix", "code_prefix_registry", ["prefix"])
        return

    _add_column_if_missing(
        inspector,
        "code_prefix_registry",
        "domain_key",
        sa.Column("domain_key", sa.String(length=50), nullable=False, server_default="system"),
    )

    inspector = sa.inspect(bind)

    columns = _column_names(inspector, "code_prefix_registry")

    if "current_number" in columns:
        op.alter_column(
            "code_prefix_registry",
            "current_number",
            existing_type=sa.Integer(),
            nullable=True,
            server_default="0",
        )

    if "padding_length" in columns:
        op.alter_column(
            "code_prefix_registry",
            "padding_length",
            existing_type=sa.Integer(),
            nullable=True,
            server_default="5",
        )

    inspector = sa.inspect(bind)

    # Align prefix length with the current model. Existing data such as USR/ROL/TBL fits safely.
    if "prefix" in _column_names(inspector, "code_prefix_registry"):
        op.alter_column(
            "code_prefix_registry",
            "prefix",
            existing_type=sa.String(length=20),
            type_=sa.String(length=10),
            existing_nullable=False,
        )

    inspector = sa.inspect(bind)

    _create_index_if_missing(
        inspector,
        "code_prefix_registry",
        "ix_code_prefix_registry_domain_key",
        ["domain_key"],
    )
    _create_index_if_missing(
        inspector,
        "code_prefix_registry",
        "ix_code_prefix_registry_entity_name",
        ["entity_name"],
    )
    _create_index_if_missing(
        inspector,
        "code_prefix_registry",
        "ix_code_prefix_registry_prefix",
        ["prefix"],
    )

    _create_unique_constraint_if_missing(
        inspector,
        "code_prefix_registry",
        "uq_code_prefix_registry_entity_name",
        ["entity_name"],
    )
    _create_unique_constraint_if_missing(
        inspector,
        "code_prefix_registry",
        "uq_code_prefix_registry_prefix",
        ["prefix"],
    )

def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    if not _table_exists(inspector, "code_prefix_registry"):
        return

    if "ix_code_prefix_registry_domain_key" in _index_names(inspector, "code_prefix_registry"):
        op.drop_index("ix_code_prefix_registry_domain_key", table_name="code_prefix_registry")

    if "uq_code_prefix_registry_prefix" in _unique_constraint_names(inspector, "code_prefix_registry"):
        op.drop_constraint("uq_code_prefix_registry_prefix", "code_prefix_registry", type_="unique")

    if "domain_key" in _column_names(inspector, "code_prefix_registry"):
        op.drop_column("code_prefix_registry", "domain_key")

    inspector = sa.inspect(bind)

    if "prefix" in _column_names(inspector, "code_prefix_registry"):
        op.alter_column(
            "code_prefix_registry",
            "prefix",
            existing_type=sa.String(length=10),
            type_=sa.String(length=20),
            existing_nullable=False,
        )
        