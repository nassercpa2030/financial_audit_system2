from __future__ import annotations

from fastapi import Form, Request, status
from fastapi.responses import RedirectResponse

from .common import assert_file_write_request_freshness, permitted_file_context_scope, record_file_audit_event


def toggle_review_scope_row(request: Request, file_id: int, row_uid: str, action_name: str = Form(''), acting_user_id: str = Form(''), file_updated_at: str = Form('')):
    with permitted_file_context_scope(request, file_id, acting_user_id) as (service, current_user, _effective_acting_user_id, engagement_file):
        assert_file_write_request_freshness(engagement_file, file_updated_at)
        if action_name == 'manual_include':
            service.review_service.update_scope_row(engagement_file, row_uid=row_uid, inclusion_mode='manual_include', reason='إضافة يدوية إلى الفحص', review_status='pending')
        elif action_name == 'manual_exclude':
            service.review_service.update_scope_row(engagement_file, row_uid=row_uid, inclusion_mode='manual_exclude', reason='استبعاد يدوي من الفحص', review_status='excluded')
        elif action_name == 'reset':
            service.review_service.update_scope_row(engagement_file, row_uid=row_uid, inclusion_mode='', reason='', review_status='pending')
        elif action_name == 'complete':
            service.review_service.update_scope_row(engagement_file, row_uid=row_uid, review_status='completed')
        elif action_name == 'pending':
            service.review_service.update_scope_row(engagement_file, row_uid=row_uid, review_status='pending')
        record_file_audit_event(service.repository.session, request=request, current_user=current_user, engagement_file=engagement_file, area_key='review', action_key='scope_toggle', summary='تحديث حالة بند في نطاق الفحص', details={'row_uid': row_uid, 'action_name': action_name})
        return RedirectResponse(url=f'/files/{file_id}/review/examination-scope', status_code=status.HTTP_303_SEE_OTHER)


def add_review_scope_note(
    request: Request,
    file_id: int,
    row_uid: str,
    note_type: str = Form('reviewer'),
    note_text: str = Form(''),
    acting_user_id: str = Form(''),
    file_updated_at: str = Form(''),
):
    with permitted_file_context_scope(request, file_id, acting_user_id) as (service, current_user, _effective_acting_user_id, engagement_file):
        assert_file_write_request_freshness(engagement_file, file_updated_at)
        if note_text.strip():
            service.review_service.add_account_note(
                engagement_file,
                row_uid=row_uid,
                note_type='quality' if note_type == 'quality' else 'reviewer',
                note_text=note_text,
                current_user=current_user,
            )
            record_file_audit_event(service.repository.session, request=request, current_user=current_user, engagement_file=engagement_file, area_key='review', action_key='scope_note', summary='إضافة ملاحظة على بند فحص', details={'row_uid': row_uid, 'note_type': note_type})
        return RedirectResponse(url=f'/files/{file_id}/review/examination-scope?note_row_uid={row_uid}', status_code=status.HTTP_303_SEE_OTHER)
