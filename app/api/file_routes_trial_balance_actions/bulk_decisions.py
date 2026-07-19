from __future__ import annotations

from fastapi import Form, Request, status
from fastapi.responses import RedirectResponse

from app.api.file_route_support import build_redirect_to_subpage

from .common import assert_file_write_request_freshness, parse_header_row_number, record_file_audit_event, tb_service_user_file_scope


def save_trial_balance_row_decisions_bulk(
    request: Request,
    file_id: int,
    row_uid: list[str] = Form(default=[]),
    decision: str = Form(...),
    section: str = Form('initial-analysis'),
    sheet_name: str = Form(''),
    header_row_number: str = Form(''),
    initial_tab: str = Form('exclusions'),
    standardized_tab: str = Form('accounts'),
    acting_user_id: str = Form(''),
    file_updated_at: str = Form(''),
):
    with tb_service_user_file_scope(request, file_id, acting_user_id, operation='files.tb.bulk_decisions') as (service, current_user, _effective_acting_user_id, engagement_file):
        assert_file_write_request_freshness(engagement_file, file_updated_at)
        updated_file = service.save_trial_balance_row_decisions_bulk(
            engagement_file=engagement_file,
            row_uids=row_uid,
            decision=decision,
        )
        record_file_audit_event(
            service.repository.session,
            request=request,
            current_user=current_user,
            engagement_file=updated_file,
            area_key='trial_balance',
            action_key='row_decisions_bulk',
            summary='تطبيق قرار جماعي على صفوف التحليل',
            details={'count': len(row_uid), 'decision': decision},
        )
        return RedirectResponse(
            url=build_redirect_to_subpage(
                updated_file,
                section=section,
                sheet_name=sheet_name or None,
                header_row_number=parse_header_row_number(header_row_number),
                initial_tab=initial_tab,
                standardized_tab=standardized_tab,
            ),
            status_code=status.HTTP_303_SEE_OTHER,
        )
