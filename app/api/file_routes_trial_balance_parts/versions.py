from __future__ import annotations

from fastapi import Form, HTTPException, Request, status

from app.api.file_route_support import file_service_scope
from app.api.file_routes_overview_parts.settings_and_archive_parts.common import assert_file_write_request_freshness, record_file_audit_event
from app.core.session_auth import resolve_current_user
from app.ui.file_view_context import build_file_detail_context
from .shared import templates


def activate_trial_balance_version(
    request: Request,
    file_id: int,
    version_id: int,
    acting_user_id: str = Form(''),
    file_updated_at: str = Form(''),
):
    with file_service_scope(operation='files.tb.activate_version') as service:
        parsed_acting_user_id = int(acting_user_id) if acting_user_id.strip().isdigit() else None
        current_user, effective_acting_user_id = resolve_current_user(request, service.repository.session, parsed_acting_user_id)
        engagement_file = service.get_file(file_id)
        if engagement_file is None:
            raise HTTPException(status_code=404, detail='الملف غير موجود')
        if not service.can_view_file(current_user, engagement_file):
            raise HTTPException(status_code=403, detail='لا تملك صلاحية تعديل هذا الملف.')

        try:
            assert_file_write_request_freshness(engagement_file, file_updated_at)
            updated_file = service.set_current_trial_balance_version(engagement_file, version_id)
            record_file_audit_event(service.repository.session, request=request, current_user=current_user, engagement_file=updated_file, area_key='trial_balance', action_key='activate_version', summary='اعتماد نسخة ميزان مراجعة حالية', details={'version_id': version_id})
            return templates.TemplateResponse(
                request=request,
                name='files/detail.html',
                context=build_file_detail_context(
                    service=service,
                    engagement_file=updated_file,
                    active_section='trial-balance',
                    current_user=current_user,
                    acting_user_id=effective_acting_user_id,
                    success_message='تم اعتماد نسخة ميزان المراجعة المختارة كنسخة حالية لهذا الملف.',
                ),
            )
        except ValueError as exc:
            return templates.TemplateResponse(
                request=request,
                name='files/detail.html',
                context=build_file_detail_context(
                    service=service,
                    engagement_file=engagement_file,
                    active_section='trial-balance',
                    current_user=current_user,
                    acting_user_id=effective_acting_user_id,
                    errors=[str(exc)],
                ),
                status_code=status.HTTP_400_BAD_REQUEST,
            )
