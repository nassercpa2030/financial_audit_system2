from __future__ import annotations

from urllib.parse import quote

from fastapi import File, Form, Query, Request, UploadFile, status
from fastapi.responses import FileResponse, PlainTextResponse, RedirectResponse

from app.api.file_route_support import build_redirect_to_subpage
from app.api.file_routes_trial_balance_parts.shared import templates
from app.ui.file_view_context import build_file_detail_context

from .common import assert_file_write_request_freshness, parse_header_row_number, record_file_audit_event, tb_service_user_file_scope


async def import_standardized_model_excel(
    request: Request,
    file_id: int,
    standardized_excel_file: UploadFile = File(...),
    section: str = Form('mapping'),
    sheet_name: str = Form(''),
    header_row_number: str = Form(''),
    initial_tab: str = Form('columns'),
    standardized_tab: str = Form('accounts'),
    acting_user_id: str = Form(''),
    file_updated_at: str = Form(''),
):
    with tb_service_user_file_scope(request, file_id, acting_user_id, operation='files.tb.import_standardized_excel') as (service, current_user, effective_acting_user_id, engagement_file):
        assert_file_write_request_freshness(engagement_file, file_updated_at)
        workbook_bytes = await standardized_excel_file.read()
        try:
            updated_file = service.import_standardized_model_excel_update(
                engagement_file=engagement_file,
                workbook_bytes=workbook_bytes,
            )
            record_file_audit_event(
                service.repository.session,
                request=request,
                current_user=current_user,
                engagement_file=updated_file,
                area_key='trial_balance',
                action_key='import_standardized_excel',
                summary='استيراد تحديث Excel للنموذج المعياري',
                details={'filename': standardized_excel_file.filename},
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
        except ValueError as exc:
            parsed_header_row_number = parse_header_row_number(header_row_number)
            return templates.TemplateResponse(
                request=request,
                name='files/detail.html',
                context=build_file_detail_context(
                    service=service,
                    engagement_file=engagement_file,
                    active_section=section,
                    current_user=current_user,
                    acting_user_id=effective_acting_user_id,
                    selected_sheet_name=sheet_name or None,
                    header_row_number=parsed_header_row_number,
                    errors=[str(exc)],
                    initial_tab=initial_tab,
                    standardized_tab=standardized_tab,
                ),
                status_code=status.HTTP_400_BAD_REQUEST,
            )


def export_standardized_model_excel(
    request: Request,
    file_id: int,
    acting_user_id: int | None = Query(default=None),
):
    with tb_service_user_file_scope(request, file_id, acting_user_id, operation='files.tb.export_standardized_excel') as (service, _current_user, _effective_acting_user_id, engagement_file):
        try:
            output_path = service.export_standardized_model_excel(engagement_file)
        except ValueError as exc:
            return PlainTextResponse(str(exc), status_code=status.HTTP_400_BAD_REQUEST)
        download_name = f'standardized_model_{engagement_file.client_name}_{engagement_file.fiscal_year_label}.xlsx'.replace('/', '-')
        content_disposition = f"attachment; filename*=UTF-8''{quote(download_name)}"
        return FileResponse(
            path=str(output_path),
            filename=download_name,
            media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            headers={'Content-Disposition': content_disposition, 'Cache-Control': 'no-store'},
        )
