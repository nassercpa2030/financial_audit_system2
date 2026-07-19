"""Adjustment action routes (approve, create manual) extracted from file_routes_adjustments.py."""
from __future__ import annotations

from fastapi import APIRouter, Form, HTTPException, Request, status
from fastapi.responses import RedirectResponse

from app.core.auth_guards import ensure_authenticated
from app.core.session_auth import resolve_current_user

from ..file_route_support import file_service_scope
from ..files_runtime import render_file_workspace
from app.api.file_routes_overview_parts.settings_and_archive_parts.common import assert_file_write_request_freshness, record_file_audit_event

router = APIRouter()


def _load_adjustment_context(request: Request, service, file_id: int, acting_user_id: str):
    parsed_acting_user_id = int(acting_user_id) if acting_user_id.strip().isdigit() else None
    current_user, effective_acting_user_id = resolve_current_user(request, service.repository.session, parsed_acting_user_id)
    auth_redirect = ensure_authenticated(current_user, next_url=f'/files/{file_id}/adjustments/working-adjustments')
    if auth_redirect is not None:
        return current_user, effective_acting_user_id, None, auth_redirect
    engagement_file = service.get_file(file_id)
    if engagement_file is None:
        raise HTTPException(status_code=404, detail='الملف غير موجود')
    if not service.can_view_file(current_user, engagement_file):
        raise HTTPException(status_code=403, detail='لا تملك صلاحية الوصول إلى هذا الملف.')
    return current_user, effective_acting_user_id, engagement_file, None


@router.post('/{file_id}/adjustments/{entry_id}/approve-difference')
def approve_difference_adjustment(
    request: Request,
    file_id: int,
    entry_id: str,
    closing_account_ref: str = Form(''),
    entry_description: str = Form(''),
    acting_user_id: str = Form(''),
    file_updated_at: str = Form(''),
):
    with file_service_scope(operation='files.adjustments.approve_difference') as service:
        current_user, effective_acting_user_id, engagement_file, auth_redirect = _load_adjustment_context(request, service, file_id, acting_user_id)
        if auth_redirect is not None:
            return auth_redirect
        raw_code, _, raw_name = str(closing_account_ref or '').partition('||')
        try:
            assert_file_write_request_freshness(engagement_file, file_updated_at)
            service.working_adjustment_service.approve_difference_entry(
                engagement_file,
                entry_id=entry_id,
                closing_account_code=raw_code,
                closing_account_name=raw_name,
                entry_description=entry_description,
            )
            record_file_audit_event(service.repository.session, request=request, current_user=current_user, engagement_file=engagement_file, area_key='adjustments', action_key='approve_difference', summary='اعتماد قيد فرق تلقائي', details={'entry_id': entry_id})
            return RedirectResponse(url=f'/files/{file_id}/adjustments/working-adjustments', status_code=status.HTTP_303_SEE_OTHER)
        except ValueError as exc:
            return render_file_workspace(
                request,
                service,
                file_id=file_id,
                active_section='adjustments',
                current_user=current_user,
                effective_acting_user_id=effective_acting_user_id,
                active_subpage_override='working-adjustments',
                errors=[str(exc)],
            )


@router.post('/{file_id}/adjustments/create-manual')
def create_manual_adjustment(
    request: Request,
    file_id: int,
    balance_layer: str = Form('movement'),
    source_account_ref: str = Form(''),
    target_account_ref: str = Form(''),
    amount: str = Form(''),
    entry_description: str = Form(''),
    acting_user_id: str = Form(''),
    file_updated_at: str = Form(''),
):
    with file_service_scope(operation='files.adjustments.create_manual') as service:
        current_user, effective_acting_user_id, engagement_file, auth_redirect = _load_adjustment_context(request, service, file_id, acting_user_id)
        if auth_redirect is not None:
            return auth_redirect
        src_code, _, src_name = str(source_account_ref or '').partition('||')
        tgt_code, _, tgt_name = str(target_account_ref or '').partition('||')
        try:
            parsed_amount = float(str(amount or '0').replace(',', '').strip() or 0.0)
        except Exception:
            parsed_amount = 0.0
        try:
            assert_file_write_request_freshness(engagement_file, file_updated_at)
            service.working_adjustment_service.create_manual_entry(
                engagement_file,
                balance_layer=balance_layer,
                source_account_code=src_code,
                source_account_name=src_name,
                target_account_code=tgt_code,
                target_account_name=tgt_name,
                amount=parsed_amount,
                description=entry_description,
            )
            record_file_audit_event(service.repository.session, request=request, current_user=current_user, engagement_file=engagement_file, area_key='adjustments', action_key='create_manual', summary='إنشاء قيد تسوية/إعادة تبويب يدوي', details={'balance_layer': balance_layer, 'amount': parsed_amount})
            return RedirectResponse(url=f'/files/{file_id}/adjustments/working-adjustments', status_code=status.HTTP_303_SEE_OTHER)
        except ValueError as exc:
            return render_file_workspace(
                request,
                service,
                file_id=file_id,
                active_section='adjustments',
                current_user=current_user,
                effective_acting_user_id=effective_acting_user_id,
                active_subpage_override='working-adjustments',
                errors=[str(exc)],
            )
