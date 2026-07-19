from __future__ import annotations

from fastapi import Form, Request, status
from fastapi.responses import RedirectResponse

from app.api.file_route_support import build_redirect_to_subpage

from .common import assert_file_write_request_freshness, parse_header_row_number, record_file_audit_event, tb_service_user_file_scope


async def save_trial_balance_account_tabs(
    request: Request,
    file_id: int,
    section: str = Form('mapping'),
    sheet_name: str = Form(''),
    header_row_number: str = Form(''),
    initial_tab: str = Form('columns'),
    standardized_tab: str = Form('accounts'),
    acting_user_id: str = Form(''),
    file_updated_at: str = Form(''),
):
    with tb_service_user_file_scope(request, file_id, acting_user_id, operation='files.tb.account_tabs') as (service, current_user, _effective_acting_user_id, engagement_file):
        assert_file_write_request_freshness(engagement_file, file_updated_at)
        form = await request.form()
        account_tabs: dict[str, dict[str, str]] = {}
        for key, value in form.multi_items():
            if '__' not in key:
                continue
            field_name, row_uid = key.split('__', 1)
            if field_name not in {'statement_tab', 'main_tab', 'sub_tab', 'detail_tab'}:
                continue
            account_tabs.setdefault(row_uid, {})[field_name] = str(value or '').strip()

        updated_file = service.save_trial_balance_account_tabs(
            engagement_file=engagement_file,
            account_tabs=account_tabs,
            merge_existing=True,
        )
        record_file_audit_event(
            service.repository.session,
            request=request,
            current_user=current_user,
            engagement_file=updated_file,
            area_key='trial_balance',
            action_key='account_tabs',
            summary='حفظ تبويبات الحسابات في النموذج المعياري',
            details={'rows': len(account_tabs)},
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
