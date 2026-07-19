"""Fix classification_paths schema to match current model.

Revision ID: 009_fix_cls_paths_schema
Revises: 008_fix_remaining_mismatches
Create Date: 2026-05-17 11:30:00.000000
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "009_fix_cls_paths_schema"
down_revision = "008_fix_remaining_mismatches"
branch_labels = None
depends_on = None


def _table_exists(inspector, table_name: str) -> bool:
    return table_name in inspector.get_table_names()


def _column_names(inspector, table_name: str) -> set[str]:
    if not _table_exists(inspector, table_name):
        return set()
    return {column["name"] for column in inspector.get_columns(table_name)}


def _constraint_names(inspector, table_name: str) -> set[str]:
    if not _table_exists(inspector, table_name):
        return set()
    names: set[str] = set()

    for fk in inspector.get_foreign_keys(table_name):
        if fk.get("name"):
            names.add(fk["name"])

    for uq in inspector.get_unique_constraints(table_name):
        if uq.get("name"):
            names.add(uq["name"])

    pk = inspector.get_pk_constraint(table_name)
    if pk.get("name"):
        names.add(pk["name"])

    return names


def _index_names(inspector, table_name: str) -> set[str]:
    if not _table_exists(inspector, table_name):
        return set()
    return {
        index["name"]
        for index in inspector.get_indexes(table_name)
        if index.get("name")
    }


def _drop_constraint_if_exists(inspector, table_name: str, constraint_name: str, constraint_type: str) -> None:
    if _table_exists(inspector, table_name) and constraint_name in _constraint_names(inspector, table_name):
        op.drop_constraint(constraint_name, table_name, type_=constraint_type)


def _drop_index_if_exists(inspector, table_name: str, index_name: str) -> None:
    if _table_exists(inspector, table_name) and index_name in _index_names(inspector, table_name):
        op.drop_index(index_name, table_name=table_name)


def _drop_classification_path_foreign_keys(inspector) -> None:
    for table_name in ("classification_memories", "standardized_account_memories"):
        if not _table_exists(inspector, table_name):
            continue

        for fk in inspector.get_foreign_keys(table_name):
            if fk.get("referred_table") == "classification_paths" and fk.get("name"):
                op.drop_constraint(fk["name"], table_name, type_="foreignkey")


def _create_new_classification_paths_table() -> None:
    op.create_table(
        "classification_paths",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("public_code", sa.String(length=50), nullable=True),
        sa.Column("statement_name", sa.String(length=100), nullable=False),
        sa.Column("main_tab", sa.String(length=100), nullable=False),
        sa.Column("sub_tab", sa.String(length=100), nullable=False),
        sa.Column("detail_tab", sa.String(length=100), nullable=False),
        sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("display_main_tab_ar", sa.String(length=100), nullable=True),
        sa.Column("display_sub_tab_ar", sa.String(length=100), nullable=True),
        sa.Column("display_detail_tab_ar", sa.String(length=100), nullable=True),
        sa.Column("display_main_tab_en", sa.String(length=100), nullable=True),
        sa.Column("display_sub_tab_en", sa.String(length=100), nullable=True),
        sa.Column("display_detail_tab_en", sa.String(length=100), nullable=True),
        sa.Column("standard_code_override", sa.String(length=30), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("public_code", name="uq_classification_paths_public_code"),
        sa.UniqueConstraint(
            "statement_name",
            "main_tab",
            "sub_tab",
            "detail_tab",
            name="uq_classification_paths_path",
        ),
    )

    op.create_index(
        op.f("ix_classification_paths_public_code"),
        "classification_paths",
        ["public_code"],
        unique=False,
    )
    op.create_index(
        op.f("ix_classification_paths_statement_name"),
        "classification_paths",
        ["statement_name"],
        unique=False,
    )
    op.create_index(
        op.f("ix_classification_paths_main_tab"),
        "classification_paths",
        ["main_tab"],
        unique=False,
    )
    op.create_index(
        op.f("ix_classification_paths_sub_tab"),
        "classification_paths",
        ["sub_tab"],
        unique=False,
    )
    op.create_index(
        op.f("ix_classification_paths_detail_tab"),
        "classification_paths",
        ["detail_tab"],
        unique=False,
    )


def _create_old_classification_paths_table() -> None:
    op.create_table(
        "classification_paths",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("code", sa.String(length=100), nullable=False),
        sa.Column("path_ar", sa.String(length=500), nullable=False),
        sa.Column("path_en", sa.String(length=500), nullable=True),
        sa.Column("level", sa.Integer(), nullable=False),
        sa.Column("parent_id", sa.Integer(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["parent_id"], ["classification_paths.id"]),
        sa.UniqueConstraint("code", name="uq_classification_paths_code"),
    )

    op.create_index(
        op.f("ix_classification_paths_code"),
        "classification_paths",
        ["code"],
        unique=False,
    )
    op.create_index(
        op.f("ix_classification_paths_level"),
        "classification_paths",
        ["level"],
        unique=False,
    )
    op.create_index(
        op.f("ix_classification_paths_parent_id"),
        "classification_paths",
        ["parent_id"],
        unique=False,
    )


def _recreate_classification_path_foreign_keys(inspector) -> None:
    if _table_exists(inspector, "classification_memories") and "classification_path_id" in _column_names(inspector, "classification_memories"):
        op.create_foreign_key(
            "fk_classification_memories_classification_path_id",
            "classification_memories",
            "classification_paths",
            ["classification_path_id"],
            ["id"],
        )

    if _table_exists(inspector, "standardized_account_memories") and "classification_path_id" in _column_names(inspector, "standardized_account_memories"):
        op.create_foreign_key(
            "fk_standardized_account_memories_classification_path_id",
            "standardized_account_memories",
            "classification_paths",
            ["classification_path_id"],
            ["id"],
        )


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    existing_columns = _column_names(inspector, "classification_paths")
    expected_new_columns = {
        "public_code",
        "statement_name",
        "main_tab",
        "sub_tab",
        "detail_tab",
        "sort_order",
    }

    if expected_new_columns.issubset(existing_columns):
        return

    _drop_classification_path_foreign_keys(inspector)

    if _table_exists(inspector, "classification_paths"):
        _drop_index_if_exists(inspector, "classification_paths", "ix_classification_paths_code")
        _drop_index_if_exists(inspector, "classification_paths", "ix_classification_paths_level")
        _drop_index_if_exists(inspector, "classification_paths", "ix_classification_paths_parent_id")

        _drop_constraint_if_exists(
            inspector,
            "classification_paths",
            "classification_paths_parent_id_fkey",
            "foreignkey",
        )
        _drop_constraint_if_exists(
            inspector,
            "classification_paths",
            "uq_classification_paths_code",
            "unique",
        )

        op.drop_table("classification_paths")

    _create_new_classification_paths_table()

    inspector = sa.inspect(bind)
    _recreate_classification_path_foreign_keys(inspector)


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    _drop_classification_path_foreign_keys(inspector)

    if _table_exists(inspector, "classification_paths"):
        _drop_index_if_exists(inspector, "classification_paths", "ix_classification_paths_public_code")
        _drop_index_if_exists(inspector, "classification_paths", "ix_classification_paths_statement_name")
        _drop_index_if_exists(inspector, "classification_paths", "ix_classification_paths_main_tab")
        _drop_index_if_exists(inspector, "classification_paths", "ix_classification_paths_sub_tab")
        _drop_index_if_exists(inspector, "classification_paths", "ix_classification_paths_detail_tab")

        _drop_constraint_if_exists(
            inspector,
            "classification_paths",
            "uq_classification_paths_public_code",
            "unique",
        )
        _drop_constraint_if_exists(
            inspector,
            "classification_paths",
            "uq_classification_paths_path",
            "unique",
        )

        op.drop_table("classification_paths")

    _create_old_classification_paths_table()

    inspector = sa.inspect(bind)
    _recreate_classification_path_foreign_keys(inspector)
