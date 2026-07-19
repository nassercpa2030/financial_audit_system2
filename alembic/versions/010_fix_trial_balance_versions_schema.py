"""Fix trial_balance_versions schema to match current model.

Revision ID: 010_fix_tb_versions_schema
Revises: 009_fix_cls_paths_schema
Create Date: 2026-05-18 10:20:00.000000
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "010_fix_tb_versions_schema"
down_revision = "009_fix_cls_paths_schema"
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
    return {index["name"] for index in inspector.get_indexes(table_name) if index.get("name")}


def _unique_constraint_names(inspector, table_name: str) -> set[str]:
    if not _table_exists(inspector, table_name):
        return set()
    return {
        constraint["name"]
        for constraint in inspector.get_unique_constraints(table_name)
        if constraint.get("name")
    }


def _foreign_key_names(inspector, table_name: str) -> set[str]:
    if not _table_exists(inspector, table_name):
        return set()
    return {
        constraint["name"]
        for constraint in inspector.get_foreign_keys(table_name)
        if constraint.get("name")
    }


def _add_column_if_missing(inspector, table_name: str, column_name: str, column: sa.Column) -> None:
    if column_name not in _column_names(inspector, table_name):
        op.add_column(table_name, column)


def _create_index_if_missing(inspector, table_name: str, index_name: str, columns: list[str], unique: bool = False) -> None:
    if index_name not in _index_names(inspector, table_name):
        op.create_index(index_name, table_name, columns, unique=unique)


def _create_unique_constraint_if_missing(inspector, table_name: str, constraint_name: str, columns: list[str]) -> None:
    if constraint_name not in _unique_constraint_names(inspector, table_name):
        op.create_unique_constraint(constraint_name, table_name, columns)


def _create_foreign_key_if_missing(
    inspector,
    source_table: str,
    constraint_name: str,
    target_table: str,
    local_cols: list[str],
    remote_cols: list[str],
) -> None:
    if constraint_name not in _foreign_key_names(inspector, source_table):
        op.create_foreign_key(
            constraint_name,
            source_table,
            target_table,
            local_cols,
            remote_cols,
        )


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    if not _table_exists(inspector, "trial_balance_versions"):
        return

    columns = _column_names(inspector, "trial_balance_versions")

    if "file_id" not in columns and "engagement_file_id" in columns:
        op.alter_column("trial_balance_versions", "engagement_file_id", new_column_name="file_id")

    inspector = sa.inspect(bind)

    if "original_name" not in _column_names(inspector, "trial_balance_versions") and "source_filename" in _column_names(inspector, "trial_balance_versions"):
        op.alter_column("trial_balance_versions", "source_filename", new_column_name="original_name")

    inspector = sa.inspect(bind)

    _add_column_if_missing(
        inspector,
        "trial_balance_versions",
        "is_current",
        sa.Column("is_current", sa.Boolean(), nullable=False, server_default=sa.false()),
    )
    _add_column_if_missing(
        inspector,
        "trial_balance_versions",
        "uploaded_at",
        sa.Column("uploaded_at", sa.DateTime(), nullable=True),
    )
    _add_column_if_missing(
        inspector,
        "trial_balance_versions",
        "note",
        sa.Column("note", sa.Text(), nullable=True),
    )
    _add_column_if_missing(
        inspector,
        "trial_balance_versions",
        "selected_sheet",
        sa.Column("selected_sheet", sa.String(length=255), nullable=True),
    )
    _add_column_if_missing(
        inspector,
        "trial_balance_versions",
        "header_row_index",
        sa.Column("header_row_index", sa.Integer(), nullable=True),
    )
    _add_column_if_missing(
        inspector,
        "trial_balance_versions",
        "mapping_json",
        sa.Column("mapping_json", sa.Text(), nullable=True),
    )
    _add_column_if_missing(
        inspector,
        "trial_balance_versions",
        "row_decisions_json",
        sa.Column("row_decisions_json", sa.Text(), nullable=True),
    )
    _add_column_if_missing(
        inspector,
        "trial_balance_versions",
        "account_tabs_json",
        sa.Column("account_tabs_json", sa.Text(), nullable=True),
    )
    _add_column_if_missing(
        inspector,
        "trial_balance_versions",
        "manual_rows_json",
        sa.Column("manual_rows_json", sa.Text(), nullable=True),
    )
    _add_column_if_missing(
        inspector,
        "trial_balance_versions",
        "auto_tab_matches_count",
        sa.Column("auto_tab_matches_count", sa.Integer(), nullable=False, server_default="0"),
    )
    _add_column_if_missing(
        inspector,
        "trial_balance_versions",
        "carry_forward_source_type",
        sa.Column("carry_forward_source_type", sa.String(length=50), nullable=True),
    )
    _add_column_if_missing(
        inspector,
        "trial_balance_versions",
        "carry_forward_source_label",
        sa.Column("carry_forward_source_label", sa.String(length=255), nullable=True),
    )
    _add_column_if_missing(
        inspector,
        "trial_balance_versions",
        "storage_mode",
        sa.Column("storage_mode", sa.String(length=50), nullable=True, server_default="live"),
    )
    _add_column_if_missing(
        inspector,
        "trial_balance_versions",
        "archived_at",
        sa.Column("archived_at", sa.DateTime(), nullable=True),
    )

    inspector = sa.inspect(bind)

    _create_index_if_missing(
        inspector,
        "trial_balance_versions",
        "ix_trial_balance_versions_file_id",
        ["file_id"],
    )
    _create_index_if_missing(
        inspector,
        "trial_balance_versions",
        "ix_trial_balance_versions_public_code",
        ["public_code"],
    )
    _create_index_if_missing(
        inspector,
        "trial_balance_versions",
        "ix_trial_balance_versions_organization_id",
        ["organization_id"],
    )

    _create_unique_constraint_if_missing(
        inspector,
        "trial_balance_versions",
        "uq_trial_balance_versions_public_code",
        ["public_code"],
    )

    _create_foreign_key_if_missing(
        inspector,
        "trial_balance_versions",
        "fk_trial_balance_versions_file_id",
        "engagement_files",
        ["file_id"],
        ["id"],
    )

    _create_foreign_key_if_missing(
        inspector,
        "trial_balance_versions",
        "fk_trial_balance_versions_organization_id",
        "organizations",
        ["organization_id"],
        ["id"],
    )


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    if not _table_exists(inspector, "trial_balance_versions"):
        return

    # Keep downgrade conservative: remove only columns/indexes introduced by this migration
    # where safe, and rename compatibility columns back.
    for index_name in (
        "ix_trial_balance_versions_file_id",
    ):
        if index_name in _index_names(inspector, "trial_balance_versions"):
            op.drop_index(index_name, table_name="trial_balance_versions")

    for constraint_name, constraint_type in (
        ("fk_trial_balance_versions_file_id", "foreignkey"),
        ("fk_trial_balance_versions_organization_id", "foreignkey"),
        ("uq_trial_balance_versions_public_code", "unique"),
    ):
        if constraint_name in _foreign_key_names(inspector, "trial_balance_versions") and constraint_type == "foreignkey":
            op.drop_constraint(constraint_name, "trial_balance_versions", type_="foreignkey")
        elif constraint_name in _unique_constraint_names(inspector, "trial_balance_versions") and constraint_type == "unique":
            op.drop_constraint(constraint_name, "trial_balance_versions", type_="unique")

    inspector = sa.inspect(bind)

    for column_name in (
        "archived_at",
        "storage_mode",
        "carry_forward_source_label",
        "carry_forward_source_type",
        "auto_tab_matches_count",
        "manual_rows_json",
        "account_tabs_json",
        "row_decisions_json",
        "mapping_json",
        "header_row_index",
        "selected_sheet",
        "note",
        "uploaded_at",
        "is_current",
    ):
        if column_name in _column_names(inspector, "trial_balance_versions"):
            op.drop_column("trial_balance_versions", column_name)
            inspector = sa.inspect(bind)

    columns = _column_names(inspector, "trial_balance_versions")

    if "source_filename" not in columns and "original_name" in columns:
        op.alter_column("trial_balance_versions", "original_name", new_column_name="source_filename")

    inspector = sa.inspect(bind)
    columns = _column_names(inspector, "trial_balance_versions")

    if "engagement_file_id" not in columns and "file_id" in columns:
        op.alter_column("trial_balance_versions", "file_id", new_column_name="engagement_file_id")
        