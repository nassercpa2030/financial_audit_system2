from __future__ import annotations

from fastapi import File, Form, Request, UploadFile, status
from fastapi.responses import RedirectResponse

from .common import assert_file_write_request_freshness, permitted_file_context_scope, record_file_audit_event, render_file_workspace


def add_review_scope_document(
    request: Request,
    file_id: int,
    row_uid: str,
    review_document: UploadFile = File(...),
    acting_user_id: str = Form(''),
    file_updated_at: str = Form(''),
):
    with permitted_file_context_scope(request, file_id, acting_user_id) as (service, current_user, effective_acting_user_id, engagement_file):
        assert_file_write_request_freshness(engagement_file, file_updated_at)
        try:
            service.review_service.add_account_document(
                engagement_file,
                row_uid=row_uid,
                upload=review_document,
                current_user=current_user,
            )
            record_file_audit_event(
                service.repository.session,
                request=request,
                current_user=current_user,
                engagement_file=engagement_file,
                area_key='review',
                action_key='scope_document',
                summary='رفع مستند لبند فحص',
                details={'row_uid': row_uid, 'filename': review_document.filename},
            )
        except ValueError as exc:
            return render_file_workspace(
                request,
                service,
                file_id=file_id,
                active_section='review',
                current_user=current_user,
                effective_acting_user_id=effective_acting_user_id,
                active_subpage_override='examination-scope',
                errors=[str(exc)],
            )
        return RedirectResponse(url=f'/files/{file_id}/review/examination-scope?note_row_uid={row_uid}', status_code=status.HTTP_303_SEE_OTHER)
