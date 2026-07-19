from __future__ import annotations

from fastapi import Query, Request

from .common import FileWorkflow, ensure_authenticated, file_service_scope, get_common_file_context, resolve_compat_current_user, templates


def list_files(request: Request, acting_user_id: int | None = Query(default=None)):
    with file_service_scope(operation='files.list') as service:
        current_user, effective_acting_user_id = resolve_compat_current_user(request, service.repository.session, acting_user_id)
        auth_redirect = ensure_authenticated(current_user, next_url='/files/')
        if auth_redirect is not None:
            return auth_redirect
        files = service.list_files(current_user=current_user)
        return templates.TemplateResponse(
            request=request,
            name='files/list.html',
            context={
                'files': files,
                'workflow': FileWorkflow,
                **get_common_file_context(service, current_user, effective_acting_user_id),
            },
        )


def new_file_form(request: Request, acting_user_id: int | None = Query(default=None)):
    with file_service_scope(operation='files.new_form') as service:
        current_user, effective_acting_user_id = resolve_compat_current_user(request, service.repository.session, acting_user_id)
        auth_redirect = ensure_authenticated(current_user, next_url='/files/new')
        if auth_redirect is not None:
            return auth_redirect
        return templates.TemplateResponse(
            request=request,
            name='files/new.html',
            context={
                'form': service.get_create_form_defaults(),
                'errors': [],
                'language_options': service.get_language_options(),
                'status_options': FileWorkflow.get_status_options(),
                **get_common_file_context(service, current_user, effective_acting_user_id),
            },
        )
