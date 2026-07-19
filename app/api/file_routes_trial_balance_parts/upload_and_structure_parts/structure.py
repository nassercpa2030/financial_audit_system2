from __future__ import annotations

from fastapi import Form, Request, status
from fastapi.responses import RedirectResponse

from app.api.file_route_support import build_redirect_to_subpage
from .common import _structure_error_response, assert_file_write_request_freshness, record_file_audit_event, templates, trial_balance_request_scope
from app.ui.file_view_context import build_file_detail_context


def save_trial_balance_structure(
    request: Request,
    file_id: int,
    selected_sheet_name: str = Form(''),
    header_row_number: str = Form(''),
    section: str = Form('trial-balance'),
    initial_tab: str = Form('columns'),
    standardized_tab: str = Form('accounts'),
    submit_action: str = Form('apply_structure'),
    acting_user_id: str = Form(''),
    file_updated_at: str = Form(''),
):
    with trial_balance_request_scope(request, file_id, acting_user_id) as (service, engagement_file, current_user, effective_acting_user_id):
        parsed_header_row_number: int | None = None
        if header_row_number.strip():
            try:
                parsed_header_row_number = int(header_row_number.strip())
            except ValueError:
                return _structure_error_response(
                    request=request,
                    service=service,
                    engagement_file=engagement_file,
                    active_section=section,
                    current_user=current_user,
                    acting_user_id=effective_acting_user_id,
                    selected_sheet_name=selected_sheet_name or None,
                    errors=['رقم صف العناوين يجب أن يكون رقمًا صحيحًا.'],
                    initial_tab=initial_tab,
                    standardized_tab=standardized_tab,
                )

        try:
            if submit_action == 'refresh_sheet':
                sheet_for_refresh = selected_sheet_name or None
                effective_header_for_refresh = parsed_header_row_number
                if sheet_for_refresh and sheet_for_refresh != engagement_file.trial_balance_selected_sheet:
                    effective_header_for_refresh = None
                return templates.TemplateResponse(
                    request=request,
                    name='files/detail.html',
                    context=build_file_detail_context(
                        service=service,
                        engagement_file=engagement_file,
                        active_section=section,
                        current_user=current_user,
                        acting_user_id=effective_acting_user_id,
                        selected_sheet_name=sheet_for_refresh,
                        header_row_number=effective_header_for_refresh,
                        success_message='تم تحديث المعاينة حسب الورقة المختارة.',
                        initial_tab=initial_tab,
                        standardized_tab=standardized_tab,
                    ),
                )

            assert_file_write_request_freshness(engagement_file, file_updated_at)
            updated_file = service.save_trial_balance_structure(
                engagement_file=engagement_file,
                selected_sheet_name=selected_sheet_name or None,
                header_row_number=parsed_header_row_number,
            )
            record_file_audit_event(
                service.repository.session,
                request=request,
                current_user=current_user,
                engagement_file=updated_file,
                area_key='trial_balance',
                action_key='structure',
                summary='حفظ إعدادات ورقة وموضع العناوين لميزان المراجعة',
                details={'sheet_name': selected_sheet_name or None, 'header_row_number': parsed_header_row_number},
            )
            return RedirectResponse(
                url=build_redirect_to_subpage(updated_file, section=section, initial_tab=initial_tab, standardized_tab=standardized_tab),
                status_code=status.HTTP_303_SEE_OTHER,
            )
        except ValueError as exc:
            return _structure_error_response(
                request=request,
                service=service,
                engagement_file=engagement_file,
                active_section=section,
                current_user=current_user,
                acting_user_id=effective_acting_user_id,
                selected_sheet_name=selected_sheet_name or None,
                header_row_number=parsed_header_row_number,
                errors=[str(exc)],
                initial_tab=initial_tab,
                standardized_tab=standardized_tab,
            )
