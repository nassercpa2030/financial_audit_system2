from __future__ import annotations

from fastapi import Query, Request

from .common import render_standard_workspace


def file_tb_upload_page(
    request: Request,
    file_id: int,
    sheet_name: str | None = Query(default=None),
    header_row_number: int | None = Query(default=None),
    initial_tab: str = Query(default="columns"),
    standardized_tab: str = Query(default="accounts"),
    acting_user_id: int | None = Query(default=None),
):
    return render_standard_workspace(
        request,
        file_id=file_id,
        active_section="trial-balance",
        acting_user_id=acting_user_id,
        sheet_name=sheet_name,
        header_row_number=header_row_number,
        initial_tab=initial_tab,
        standardized_tab=standardized_tab,
    )


def file_tb_structure_page(
    request: Request,
    file_id: int,
    sheet_name: str | None = Query(default=None),
    header_row_number: int | None = Query(default=None),
    initial_tab: str = Query(default="columns"),
    standardized_tab: str = Query(default="accounts"),
    acting_user_id: int | None = Query(default=None),
):
    return render_standard_workspace(
        request,
        file_id=file_id,
        active_section="trial-balance",
        acting_user_id=acting_user_id,
        sheet_name=sheet_name,
        header_row_number=header_row_number,
        initial_tab=initial_tab,
        standardized_tab=standardized_tab,
    )


def file_tb_columns_page(
    request: Request,
    file_id: int,
    sheet_name: str | None = Query(default=None),
    header_row_number: int | None = Query(default=None),
    standardized_tab: str = Query(default="accounts"),
    acting_user_id: int | None = Query(default=None),
):
    return render_standard_workspace(
        request,
        file_id=file_id,
        active_section="initial-analysis",
        acting_user_id=acting_user_id,
        sheet_name=sheet_name,
        header_row_number=header_row_number,
        initial_tab="columns",
        standardized_tab=standardized_tab,
    )


def file_initial_rows_page(
    request: Request,
    file_id: int,
    sheet_name: str | None = Query(default=None),
    header_row_number: int | None = Query(default=None),
    standardized_tab: str = Query(default="accounts"),
    acting_user_id: int | None = Query(default=None),
):
    return render_standard_workspace(
        request,
        file_id=file_id,
        active_section="initial-analysis",
        acting_user_id=acting_user_id,
        sheet_name=sheet_name,
        header_row_number=header_row_number,
        initial_tab="columns",
        standardized_tab=standardized_tab,
    )


def file_initial_exclusions_page(
    request: Request,
    file_id: int,
    sheet_name: str | None = Query(default=None),
    header_row_number: int | None = Query(default=None),
    standardized_tab: str = Query(default="accounts"),
    acting_user_id: int | None = Query(default=None),
):
    return render_standard_workspace(
        request,
        file_id=file_id,
        active_section="initial-analysis",
        acting_user_id=acting_user_id,
        sheet_name=sheet_name,
        header_row_number=header_row_number,
        initial_tab="exclusions",
        standardized_tab=standardized_tab,
    )


def file_mapping_page(
    request: Request,
    file_id: int,
    mapping_page: str,
    sheet_name: str | None = Query(default=None),
    header_row_number: int | None = Query(default=None),
    initial_tab: str = Query(default="columns"),
    acting_user_id: int | None = Query(default=None),
):
    standardized_tab = mapping_page if mapping_page in {"accounts", "exceptions", "results", "pivot"} else "accounts"
    return render_standard_workspace(
        request,
        file_id=file_id,
        active_section="mapping",
        acting_user_id=acting_user_id,
        sheet_name=sheet_name,
        header_row_number=header_row_number,
        initial_tab=initial_tab,
        standardized_tab=standardized_tab,
    )
