from __future__ import annotations

from datetime import datetime

from fastapi import Form, Request, status
from fastapi.responses import RedirectResponse

from .common import FileWorkflow, build_file_subpage_url, ensure_authenticated, file_service_scope, get_common_file_context, resolve_compat_current_user, templates


def create_file(
    request: Request,
    client_id: str = Form(...),
    period_end: str = Form(...),
    fiscal_year_label: str = Form(...),
    file_status: str = Form(...),
    report_language: str = Form(...),
    system_language: str = Form(...),
    external_reference: str = Form(''),
    reviewer_name: str = Form(''),
    audit_manager_name: str = Form(''),
    notes_summary: str = Form(''),
    acting_user_id: str = Form(''),
):
    parsed_acting_user_id = int(acting_user_id) if acting_user_id.strip().isdigit() else None
    with file_service_scope(operation='files.create') as service:
        current_user, effective_acting_user_id = resolve_compat_current_user(request, service.repository.session, parsed_acting_user_id)
        form_data = {
            'client_id': client_id,
            'period_end': period_end,
            'fiscal_year_label': fiscal_year_label,
            'file_status': file_status,
            'report_language': report_language,
            'system_language': system_language,
            'external_reference': external_reference,
            'reviewer_name': reviewer_name,
            'audit_manager_name': audit_manager_name,
            'notes_summary': notes_summary,
        }
        errors: list[str] = []
        try:
            parsed_period_end = datetime.strptime(period_end, '%Y-%m-%d').date()
        except ValueError:
            parsed_period_end = None
            errors.append('تاريخ نهاية الفترة غير صحيح.')

        try:
            validated_status = FileWorkflow.validate_initial_status(file_status)
        except ValueError as exc:
            validated_status = 'draft'
            errors.append(str(exc))

        if current_user is None:
            errors.append('اختر المستخدم التشغيلي أولًا حتى يُربط الملف بالمنشئ والفريق.')
        if not client_id.strip():
            errors.append('اختر العميل من سجل العملاء أولًا.')

        if errors:
            return templates.TemplateResponse(
                request=request,
                name='files/new.html',
                context={
                    'form': form_data,
                    'errors': errors,
                    'language_options': service.get_language_options(),
                    'status_options': FileWorkflow.get_status_options(),
                    **get_common_file_context(service, current_user, effective_acting_user_id),
                },
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        parsed_client_id = int(client_id) if client_id.strip().isdigit() else 0
        try:
            engagement_file = service.create_file(
                client_id=parsed_client_id,
                period_end=parsed_period_end,
                fiscal_year_label=fiscal_year_label,
                file_status=validated_status,
                report_language=report_language,
                system_language=system_language,
                external_reference=external_reference,
                reviewer_name=reviewer_name,
                audit_manager_name=audit_manager_name,
                notes_summary=notes_summary,
                current_user=current_user,
            )
            return RedirectResponse(url=build_file_subpage_url(engagement_file.id, 'overview'), status_code=status.HTTP_303_SEE_OTHER)
        except ValueError as exc:
            auth_redirect = ensure_authenticated(current_user, next_url='/files/new')
            if auth_redirect is not None:
                return auth_redirect
            return templates.TemplateResponse(
                request=request,
                name='files/new.html',
                context={
                    'form': form_data,
                    'errors': [str(exc)],
                    'language_options': service.get_language_options(),
                    'status_options': FileWorkflow.get_status_options(),
                    **get_common_file_context(service, current_user, effective_acting_user_id),
                },
                status_code=status.HTTP_400_BAD_REQUEST,
            )
