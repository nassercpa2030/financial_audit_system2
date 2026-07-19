from __future__ import annotations

from fastapi import Form, Request, status
from fastapi.responses import RedirectResponse

from .common import assert_file_write_request_freshness, permitted_file_context_scope, record_file_audit_event, render_file_workspace


def transition_file_to_review(request: Request, file_id: int, acting_user_id: str = Form(''), file_updated_at: str = Form('')):
    with permitted_file_context_scope(request, file_id, acting_user_id) as (service, current_user, effective_acting_user_id, engagement_file):
        assert_file_write_request_freshness(engagement_file, file_updated_at)
        try:
            updated_file = service.transition_to_review(engagement_file, current_user=current_user)
            record_file_audit_event(service.repository.session, request=request, current_user=current_user, engagement_file=updated_file, area_key='review', action_key='transition_to_review', summary='نقل الملف إلى مرحلة المراجعة', details=None)
            return RedirectResponse(url=f'/files/{updated_file.id}/review/materiality', status_code=status.HTTP_303_SEE_OTHER)
        except ValueError as exc:
            return render_file_workspace(
                request,
                service,
                file_id=file_id,
                active_section='mapping',
                current_user=current_user,
                effective_acting_user_id=effective_acting_user_id,
                standardized_tab='accounts',
                errors=[str(exc)],
            )


def reopen_file_for_preparation(request: Request, file_id: int, acting_user_id: str = Form(''), file_updated_at: str = Form('')):
    with permitted_file_context_scope(request, file_id, acting_user_id) as (service, current_user, _effective_acting_user_id, engagement_file):
        assert_file_write_request_freshness(engagement_file, file_updated_at)
        updated_file = service.reopen_for_preparation(engagement_file)
        record_file_audit_event(service.repository.session, request=request, current_user=current_user, engagement_file=updated_file, area_key='review', action_key='reopen_preparation', summary='إعادة الملف إلى مرحلة التجهيز', details=None)
        return RedirectResponse(url=f'/files/{updated_file.id}/mapping/accounts', status_code=status.HTTP_303_SEE_OTHER)
