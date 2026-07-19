from __future__ import annotations

from fastapi import Query
from fastapi.responses import RedirectResponse

from .common import build_file_subpage_url, subpage_key_from_state


def file_detail_redirect(
    file_id: int,
    section: str = Query("overview"),
    sheet_name: str | None = Query(default=None),
    header_row_number: int | None = Query(default=None),
    initial_tab: str = Query(default="columns"),
    standardized_tab: str = Query(default="accounts"),
):
    subpage = subpage_key_from_state(section, initial_tab, standardized_tab)
    return RedirectResponse(
        url=build_file_subpage_url(
            file_id,
            subpage,
            sheet_name=sheet_name,
            header_row_number=header_row_number,
            initial_tab=initial_tab,
            standardized_tab=standardized_tab,
        ),
        status_code=303,
    )
