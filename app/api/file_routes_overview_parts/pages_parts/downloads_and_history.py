from __future__ import annotations

from fastapi import HTTPException, Query, Request
from fastapi.responses import FileResponse

from app.api.file_route_support import file_service_scope
from app.core.auth_guards import ensure_authenticated
from app.core.session_auth import resolve_current_user
from app.services.reporting.docx_template_export_service import DOCXTemplateExportService
from app.services.reporting.report_library_service import ReportLibraryService

from .common import render_standard_workspace


def file_report_settings_page(request: Request, file_id: int, acting_user_id: int | None = Query(default=None)):
    return render_standard_workspace(
        request,
        file_id=file_id,
        active_section='outputs',
        acting_user_id=acting_user_id,
        active_subpage_override='report-settings',
    )


def file_reports_page(request: Request, file_id: int, acting_user_id: int | None = Query(default=None)):
    return render_standard_workspace(request, file_id=file_id, active_section='outputs', acting_user_id=acting_user_id)


def file_attachments_page(request: Request, file_id: int, acting_user_id: int | None = Query(default=None)):
    return render_standard_workspace(request, file_id=file_id, active_section='outputs', acting_user_id=acting_user_id)


def file_history_page(request: Request, file_id: int, acting_user_id: int | None = Query(default=None)):
    return render_standard_workspace(request, file_id=file_id, active_section='notes', acting_user_id=acting_user_id)


def download_odt_report(
    request: Request,
    file_id: int,
    template_code: str = Query(default='financial_statements_ar_basic'),
    acting_user_id: int | None = Query(default=None),
):
    with file_service_scope(operation='files.outputs.download_odt') as service:
        current_user, _effective_acting_user_id = resolve_current_user(request, service.repository.session, acting_user_id)
        auth_redirect = ensure_authenticated(current_user, next_url=f'/files/{file_id}')
        if auth_redirect is not None:
            return auth_redirect
        engagement_file = service.repository.get_by_id(file_id, organization_id=getattr(current_user, 'organization_id', None))
        if engagement_file is None:
            raise HTTPException(status_code=404, detail='الملف غير موجود')
        if not service.can_view_file(current_user, engagement_file):
            raise HTTPException(status_code=403, detail='لا تملك صلاحية الوصول إلى هذا الملف.')
        workspace = service.get_statements_workspace(engagement_file)
        try:
            output_path = service.odt_export_service.export_financial_statements_odt(
                engagement_file,
                workspace,
                template_code=template_code,
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return FileResponse(
            path=str(output_path),
            filename=output_path.name,
            media_type='application/vnd.oasis.opendocument.text',
        )


def download_docx_report(
    request: Request,
    file_id: int,
    template_code: str = Query(default='company_financial_statements_ar_two_years'),
    acting_user_id: int | None = Query(default=None),
):
    with file_service_scope(operation='files.outputs.download_docx') as service:
        current_user, _effective_acting_user_id = resolve_current_user(
            request,
            service.repository.session,
            acting_user_id,
        )
        auth_redirect = ensure_authenticated(current_user, next_url=f'/files/{file_id}')
        if auth_redirect is not None:
            return auth_redirect

        engagement_file = service.repository.get_by_id(
            file_id,
            organization_id=getattr(current_user, 'organization_id', None),
        )
        if engagement_file is None:
            raise HTTPException(status_code=404, detail='الملف غير موجود')
        if not service.can_view_file(current_user, engagement_file):
            raise HTTPException(status_code=403, detail='لا تملك صلاحية الوصول إلى هذا الملف.')

        company_name = (
            getattr(engagement_file, 'client_name', None)
            or getattr(engagement_file, 'name', None)
            or getattr(engagement_file, 'title', None)
            or f'file_{file_id}'
        )

        try:
            report_library_context = ReportLibraryService(
                service.repository.session
            ).build_context(engagement_file)

            result = DOCXTemplateExportService().export_template_copy(
                file_id=file_id,
                company_name=company_name,
                period_end=getattr(engagement_file, 'period_end', None),
                fiscal_year_label=getattr(engagement_file, 'fiscal_year_label', None),
                template_code=template_code,
                report_library_context=report_library_context,
            )
        except FileNotFoundError as exc:
            raise HTTPException(status_code=500, detail=str(exc)) from exc

        return FileResponse(
            path=str(result.output_path),
            filename=result.filename,
            media_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        )
