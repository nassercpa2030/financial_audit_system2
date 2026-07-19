from __future__ import annotations

from fastapi import Request

from app.api.file_route_support import file_service_scope
from app.core.session_auth import resolve_current_user
from app.api.file_routes_overview_parts.shared import render_file_workspace


def render_standard_workspace(
    request: Request,
    *,
    file_id: int,
    active_section: str,
    acting_user_id: int | None,
    active_subpage_override: str | None = None,
    sheet_name: str | None = None,
    header_row_number: int | None = None,
    initial_tab: str | None = None,
    standardized_tab: str | None = None,
):
    with file_service_scope(operation=f'files.workspace.{active_section}') as service:
        current_user, effective_acting_user_id = resolve_current_user(
            request,
            service.repository.session,
            acting_user_id,
        )
        kwargs = {
            'request': request,
            'service': service,
            'file_id': file_id,
            'active_section': active_section,
            'current_user': current_user,
            'effective_acting_user_id': effective_acting_user_id,
        }
        if active_subpage_override is not None:
            kwargs['active_subpage_override'] = active_subpage_override
        if sheet_name is not None:
            kwargs['sheet_name'] = sheet_name
        if header_row_number is not None:
            kwargs['header_row_number'] = header_row_number
        if initial_tab is not None:
            kwargs['initial_tab'] = initial_tab
        if standardized_tab is not None:
            kwargs['standardized_tab'] = standardized_tab
        return render_file_workspace(**kwargs)
