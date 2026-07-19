from __future__ import annotations

from fastapi import Form, Request, status
from fastapi.responses import RedirectResponse

from .common import assert_file_write_request_freshness, build_redirect_to_subpage, mapping_context_scope, record_file_audit_event


def save_trial_balance_row_decision(
    request: Request,
    file_id: int,
    row_uid: str = Form(...),
    decision: str = Form(...),
    section: str = Form('initial-analysis'),
    sheet_name: str = Form(''),
    header_row_number: str = Form(''),
    initial_tab: str = Form('exclusions'),
    standardized_tab: str = Form('accounts'),
    acting_user_id: str = Form(''),
    file_updated_at: str = Form(''),
):
    with mapping_context_scope(request, file_id, acting_user_id) as (service, current_user, _effective_acting_user_id, engagement_file):
        assert_file_write_request_freshness(engagement_file, file_updated_at)
        updated_file = service.save_trial_balance_row_decision(
            engagement_file=engagement_file,
            row_uid=row_uid,
            decision=decision,
        )
        record_file_audit_event(
            service.repository.session,
            request=request,
            current_user=current_user,
            engagement_file=updated_file,
            area_key='trial_balance',
            action_key='row_decision',
            summary='تحديث قرار صف في التحليل الأولي',
            details={'row_uid': row_uid, 'decision': decision},
        )
        parsed_header_row_number = int(header_row_number) if str(header_row_number).strip().isdigit() else None
        return RedirectResponse(
            url=build_redirect_to_subpage(
                updated_file,
                section=section,
                sheet_name=sheet_name or None,
                header_row_number=parsed_header_row_number,
                initial_tab=initial_tab,
                standardized_tab=standardized_tab,
            ),
            status_code=status.HTTP_303_SEE_OTHER,
        )
