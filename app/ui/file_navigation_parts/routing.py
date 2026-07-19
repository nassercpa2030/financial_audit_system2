from __future__ import annotations

from urllib.parse import urlencode

from .config import SUBPAGE_ROUTE_MAP


def build_file_subpage_url(
    file_id: int,
    subpage_key: str,
    *,
    sheet_name: str | None = None,
    header_row_number: int | None = None,
    initial_tab: str | None = None,
    standardized_tab: str | None = None,
) -> str:
    route_template = SUBPAGE_ROUTE_MAP.get(subpage_key, "/files/{file_id}/overview")
    query_params: dict[str, str | int] = {}
    if sheet_name:
        query_params["sheet_name"] = sheet_name
    if header_row_number is not None:
        query_params["header_row_number"] = header_row_number
    if initial_tab:
        query_params["initial_tab"] = initial_tab
    if standardized_tab:
        query_params["standardized_tab"] = standardized_tab
    base = route_template.format(file_id=file_id)
    return f"{base}?{urlencode(query_params)}" if query_params else base
