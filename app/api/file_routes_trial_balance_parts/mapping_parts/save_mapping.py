from __future__ import annotations

from fastapi import Form, Request, status
from fastapi.responses import RedirectResponse

from .common import assert_file_write_request_freshness, build_file_detail_context, build_redirect_to_subpage, mapping_context_scope, record_file_audit_event, templates


def save_trial_balance_mapping(
    request: Request,
    file_id: int,
    selected_sheet_name: str = Form(''),
    header_row_number: str = Form(''),
    section: str = Form('initial-analysis'),
    initial_tab: str = Form('columns'),
    standardized_tab: str = Form('accounts'),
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
    acting_user_id: str = Form(''),
    file_updated_at: str = Form(''),
):
    with mapping_context_scope(request, file_id, acting_user_id) as (service, current_user, effective_acting_user_id, engagement_file):
        parsed_header_row_number: int | None = None
        if header_row_number.strip():
            try:
                parsed_header_row_number = int(header_row_number.strip())
            except ValueError:
                return templates.TemplateResponse(
                    request=request,
                    name='files/detail.html',
                    context=build_file_detail_context(
                        service=service,
                        engagement_file=engagement_file,
                        active_section=section,
                        current_user=current_user,
                        acting_user_id=effective_acting_user_id,
                        selected_sheet_name=selected_sheet_name or None,
                        errors=['رقم صف العناوين يجب أن يكون رقمًا صحيحًا.'],
                        initial_tab=initial_tab,
                        standardized_tab=standardized_tab,
                    ),
                    status_code=status.HTTP_400_BAD_REQUEST,
                )

        mapping = {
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
        }
        try:
            assert_file_write_request_freshness(engagement_file, file_updated_at)
            updated_file = service.save_trial_balance_mapping(
                engagement_file=engagement_file,
                selected_sheet_name=selected_sheet_name or None,
                header_row_number=parsed_header_row_number,
                mapping=mapping,
            )
            record_file_audit_event(
                service.repository.session,
                request=request,
                current_user=current_user,
                engagement_file=updated_file,
                area_key='trial_balance',
                action_key='mapping',
                summary='حفظ ربط أعمدة ميزان المراجعة',
                details={'sheet_name': selected_sheet_name or None},
            )
            return RedirectResponse(
                url=build_redirect_to_subpage(updated_file, section=section, initial_tab='columns', standardized_tab=standardized_tab),
                status_code=status.HTTP_303_SEE_OTHER,
            )
        except ValueError as exc:
            return templates.TemplateResponse(
                request=request,
                name='files/detail.html',
                context=build_file_detail_context(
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
                ),
                status_code=status.HTTP_400_BAD_REQUEST,
            )
