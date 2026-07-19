from __future__ import annotations

from fastapi import Query, Request, status

from .common import FileResponse, PlainTextResponse, mapping_context_scope, quote


def export_standardized_model_excel(
    request: Request,
    file_id: int,
    acting_user_id: int | None = Query(default=None),
):
    with mapping_context_scope(request, file_id, acting_user_id) as (service, _current_user, _effective_acting_user_id, engagement_file):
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
