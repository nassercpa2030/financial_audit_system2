"""Admin classification-path CRUD routes extracted from admin_routes.py."""
from __future__ import annotations

from fastapi import APIRouter, Form, Request, status
from fastapi.responses import RedirectResponse

from app.core.auth_guards import ensure_admin
from app.core.session_auth import resolve_auth_state

from .context import access_service_scope, build_access_context, templates

router = APIRouter()


@router.post('/classification-paths')
def create_classification_path(request: Request, statement_name: str = Form(...), main_tab: str = Form(...), sub_tab: str = Form(...), detail_tab: str = Form(...), sort_order: str = Form('0'), is_active: str = Form('1')):
    classification_form = {'id': '', 'statement_name': statement_name, 'main_tab': main_tab, 'sub_tab': sub_tab, 'detail_tab': detail_tab, 'sort_order': sort_order, 'is_active': is_active}
    with access_service_scope(operation='admin.create_classification_path') as service:
        auth_state = resolve_auth_state(request, service.repository.session)
        ensure_admin(auth_state.current_user)
        try:
            service.create_classification_path(statement_name=statement_name, main_tab=main_tab, sub_tab=sub_tab, detail_tab=detail_tab, sort_order=sort_order, is_active=(is_active == '1'))
            return RedirectResponse(url='/admin/access-control?tab=classification', status_code=status.HTTP_303_SEE_OTHER)
        except ValueError as exc:
            return templates.TemplateResponse(request=request, name='admin/access_control.html', context=build_access_context(service=service, current_user=auth_state.current_user, active_tab='classification', errors=[str(exc)], classification_form=classification_form), status_code=status.HTTP_400_BAD_REQUEST)


@router.post('/classification-paths/{path_id}/update')
def update_classification_path(request: Request, path_id: int, statement_name: str = Form(...), main_tab: str = Form(...), sub_tab: str = Form(...), detail_tab: str = Form(...), sort_order: str = Form('0'), is_active: str = Form('1')):
    classification_form = {'id': str(path_id), 'statement_name': statement_name, 'main_tab': main_tab, 'sub_tab': sub_tab, 'detail_tab': detail_tab, 'sort_order': sort_order, 'is_active': is_active}
    with access_service_scope(operation='admin.update_classification_path') as service:
        auth_state = resolve_auth_state(request, service.repository.session)
        ensure_admin(auth_state.current_user)
        try:
            service.update_classification_path(path_id=str(path_id), statement_name=statement_name, main_tab=main_tab, sub_tab=sub_tab, detail_tab=detail_tab, sort_order=sort_order, is_active=(is_active == '1'))
            return RedirectResponse(url='/admin/access-control?tab=classification', status_code=status.HTTP_303_SEE_OTHER)
        except ValueError as exc:
            return templates.TemplateResponse(request=request, name='admin/access_control.html', context=build_access_context(service=service, current_user=auth_state.current_user, active_tab='classification', errors=[str(exc)], classification_form=classification_form, editing_path_id=path_id), status_code=status.HTTP_400_BAD_REQUEST)
