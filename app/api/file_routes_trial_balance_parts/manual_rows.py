from __future__ import annotations

from fastapi import Form, HTTPException, Request, status
from fastapi.responses import RedirectResponse

from app.api.file_route_support import build_redirect_to_subpage, file_service_scope
from app.api.file_routes_overview_parts.settings_and_archive_parts.common import assert_file_write_request_freshness, record_file_audit_event
from app.core.session_auth import resolve_current_user


def add_trial_balance_manual_row(
    request: Request,
    file_id: int,
    after_row_uid: str = Form(''),
    section: str = Form('initial-analysis'),
    sheet_name: str = Form(''),
    header_row_number: str = Form(''),
    initial_tab: str = Form('exclusions'),
    standardized_tab: str = Form('accounts'),
    acting_user_id: str = Form(''),
    file_updated_at: str = Form(''),
):
    with file_service_scope(operation='files.tb.manual_rows.add') as service:
        parsed_acting_user_id = int(acting_user_id) if acting_user_id.strip().isdigit() else None
        current_user, _effective_acting_user_id = resolve_current_user(request, service.repository.session, parsed_acting_user_id)
        engagement_file = service.get_file(file_id)
        if engagement_file is None:
            raise HTTPException(status_code=404, detail='الملف غير موجود')
        if not service.can_view_file(current_user, engagement_file):
            raise HTTPException(status_code=403, detail='لا تملك صلاحية تعديل هذا الملف.')
        assert_file_write_request_freshness(engagement_file, file_updated_at)
        updated_file = service.add_trial_balance_manual_row(engagement_file=engagement_file, after_row_uid=after_row_uid)
        record_file_audit_event(service.repository.session, request=request, current_user=current_user, engagement_file=updated_file, area_key='trial_balance', action_key='manual_row_add', summary='إضافة صف يدوي في ميزان المراجعة', details={'after_row_uid': after_row_uid})
        return RedirectResponse(url=build_redirect_to_subpage(updated_file, section=section, sheet_name=sheet_name or None, header_row_number=int(header_row_number) if header_row_number else None, initial_tab=initial_tab, standardized_tab=standardized_tab), status_code=status.HTTP_303_SEE_OTHER)


def save_trial_balance_manual_row(
    request: Request,
    file_id: int,
    row_uid: str = Form(...),
    account_display: str = Form(''),
    account_code: str = Form(''),
    account_name: str = Form(''),
    opening_debit: str = Form(''),
    opening_credit: str = Form(''),
    period_debit: str = Form(''),
    period_credit: str = Form(''),
    closing_debit: str = Form(''),
    closing_credit: str = Form(''),
    closing_balance: str = Form(''),
    section: str = Form('initial-analysis'),
    sheet_name: str = Form(''),
    header_row_number: str = Form(''),
    initial_tab: str = Form('exclusions'),
    standardized_tab: str = Form('accounts'),
    acting_user_id: str = Form(''),
    file_updated_at: str = Form(''),
):
    with file_service_scope(operation='files.tb.manual_rows.save') as service:
        parsed_acting_user_id = int(acting_user_id) if acting_user_id.strip().isdigit() else None
        current_user, _effective_acting_user_id = resolve_current_user(request, service.repository.session, parsed_acting_user_id)
        engagement_file = service.get_file(file_id)
        if engagement_file is None:
            raise HTTPException(status_code=404, detail='الملف غير موجود')
        if not service.can_view_file(current_user, engagement_file):
            raise HTTPException(status_code=403, detail='لا تملك صلاحية تعديل هذا الملف.')
        assert_file_write_request_freshness(engagement_file, file_updated_at)
        updated_file = service.save_trial_balance_manual_row(
            engagement_file=engagement_file,
            row_uid=row_uid,
            payload={
                'account_display': account_display,
                'account_code': account_code,
                'account_name': account_name,
                'opening_debit': opening_debit,
                'opening_credit': opening_credit,
                'period_debit': period_debit,
                'period_credit': period_credit,
                'closing_debit': closing_debit,
                'closing_credit': closing_credit,
                'closing_balance': closing_balance,
            },
        )
        record_file_audit_event(service.repository.session, request=request, current_user=current_user, engagement_file=updated_file, area_key='trial_balance', action_key='manual_row_save', summary='حفظ صف يدوي في ميزان المراجعة', details={'row_uid': row_uid})
        return RedirectResponse(url=build_redirect_to_subpage(updated_file, section=section, sheet_name=sheet_name or None, header_row_number=int(header_row_number) if header_row_number else None, initial_tab=initial_tab, standardized_tab=standardized_tab), status_code=status.HTTP_303_SEE_OTHER)


def delete_trial_balance_manual_row(
    request: Request,
    file_id: int,
    row_uid: str = Form(...),
    section: str = Form('initial-analysis'),
    sheet_name: str = Form(''),
    header_row_number: str = Form(''),
    initial_tab: str = Form('exclusions'),
    standardized_tab: str = Form('accounts'),
    acting_user_id: str = Form(''),
    file_updated_at: str = Form(''),
):
    with file_service_scope(operation='files.tb.manual_rows.delete') as service:
        parsed_acting_user_id = int(acting_user_id) if acting_user_id.strip().isdigit() else None
        current_user, _effective_acting_user_id = resolve_current_user(request, service.repository.session, parsed_acting_user_id)
        engagement_file = service.get_file(file_id)
        if engagement_file is None:
            raise HTTPException(status_code=404, detail='الملف غير موجود')
        if not service.can_view_file(current_user, engagement_file):
            raise HTTPException(status_code=403, detail='لا تملك صلاحية تعديل هذا الملف.')
        assert_file_write_request_freshness(engagement_file, file_updated_at)
        updated_file = service.delete_trial_balance_manual_row(engagement_file=engagement_file, row_uid=row_uid)
        record_file_audit_event(service.repository.session, request=request, current_user=current_user, engagement_file=updated_file, area_key='trial_balance', action_key='manual_row_delete', summary='حذف صف يدوي من ميزان المراجعة', details={'row_uid': row_uid})
        return RedirectResponse(url=build_redirect_to_subpage(updated_file, section=section, sheet_name=sheet_name or None, header_row_number=int(header_row_number) if header_row_number else None, initial_tab=initial_tab, standardized_tab=standardized_tab), status_code=status.HTTP_303_SEE_OTHER)
