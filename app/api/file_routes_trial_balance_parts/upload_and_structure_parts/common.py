from __future__ import annotations

from contextlib import contextmanager

from fastapi import Form, HTTPException, Request, status
from fastapi.responses import RedirectResponse

from app.api.file_route_support import build_redirect_to_subpage, file_service_scope
from app.api.file_routes_overview_parts.settings_and_archive_parts.common import assert_file_write_request_freshness, record_file_audit_event
from app.core.session_auth import resolve_current_user
from app.ui.file_view_context import build_file_detail_context
from ..shared import templates


@contextmanager
def trial_balance_request_scope(request: Request, file_id: int, acting_user_id: str):
    with file_service_scope(operation='files.trial_balance.request') as service:
        parsed_acting_user_id = int(acting_user_id) if acting_user_id.strip().isdigit() else None
        current_user, effective_acting_user_id = resolve_current_user(request, service.repository.session, parsed_acting_user_id)
        engagement_file = service.get_file(file_id)
        if engagement_file is None:
            raise HTTPException(status_code=404, detail='الملف غير موجود')
        if not service.can_view_file(current_user, engagement_file):
            raise HTTPException(status_code=403, detail='لا تملك صلاحية تعديل هذا الملف.')
        yield service, engagement_file, current_user, effective_acting_user_id


def _structure_error_response(*, request: Request, service, engagement_file, active_section: str, current_user, acting_user_id: int | None, selected_sheet_name: str | None = None, header_row_number: int | None = None, errors: list[str] | None = None, initial_tab: str = 'columns', standardized_tab: str = 'accounts', status_code: int = status.HTTP_400_BAD_REQUEST):
    return templates.TemplateResponse(
        request=request,
        name='files/detail.html',
        context=build_file_detail_context(
            service=service,
            engagement_file=engagement_file,
            active_section=active_section,
            current_user=current_user,
            acting_user_id=acting_user_id,
            selected_sheet_name=selected_sheet_name,
            header_row_number=header_row_number,
            errors=errors or [],
            initial_tab=initial_tab,
            standardized_tab=standardized_tab,
        ),
        status_code=status_code,
    )
