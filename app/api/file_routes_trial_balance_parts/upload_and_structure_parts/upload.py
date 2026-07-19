from __future__ import annotations

from fastapi import File, Form, Request, UploadFile, status

from app.ui.file_view_context import build_file_detail_context

from .common import assert_file_write_request_freshness, record_file_audit_event, templates, trial_balance_request_scope


def upload_trial_balance(
    request: Request,
    file_id: int,
    trial_balance_file: UploadFile = File(...),
    trial_balance_note: str = Form(''),
    acting_user_id: str = Form(''),
    file_updated_at: str = Form(''),
):
    with trial_balance_request_scope(request, file_id, acting_user_id) as (service, engagement_file, current_user, effective_acting_user_id):
        assert_file_write_request_freshness(engagement_file, file_updated_at)
        try:
            updated_file = service.upload_trial_balance(
                engagement_file=engagement_file,
                trial_balance_file=trial_balance_file,
                note=trial_balance_note,
            )
            record_file_audit_event(
                service.repository.session,
                request=request,
                current_user=current_user,
                engagement_file=updated_file,
                area_key='trial_balance',
                action_key='upload',
                summary='رفع نسخة ميزان مراجعة جديدة',
                details={'filename': trial_balance_file.filename},
            )
            return templates.TemplateResponse(
                request=request,
                name='files/detail.html',
                context=build_file_detail_context(
                    service=service,
                    engagement_file=updated_file,
                    active_section='trial-balance',
                    current_user=current_user,
                    acting_user_id=effective_acting_user_id,
                    success_message='تم رفع ميزان المراجعة بنجاح، وتمت قراءة الملف وعرض معاينة أولية له داخل الصفحة.',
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
