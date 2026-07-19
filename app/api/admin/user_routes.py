"""Admin user CRUD routes extracted from admin_routes.py."""
from __future__ import annotations

from fastapi import APIRouter, Form, Request, status
from fastapi.responses import RedirectResponse

from app.core.auth_guards import ensure_admin, login_redirect_response
from app.core.session_auth import resolve_auth_state

from .context import access_service_scope, build_access_context, templates

router = APIRouter()


@router.get('/access-control')
def access_control_page(request: Request, tab: str = 'users', edit_user_id: int | None = None, edit_team_id: int | None = None, edit_path_id: int | None = None):
    with access_service_scope(operation='admin.access_control_page') as service:
        auth_state = resolve_auth_state(request, service.repository.session)
        if auth_state.current_user is None:
            return login_redirect_response('/admin/access-control')
        ensure_admin(auth_state.current_user)
        return templates.TemplateResponse(request=request, name='admin/access_control.html', context=build_access_context(service=service, current_user=auth_state.current_user, active_tab=tab, editing_user_id=edit_user_id, editing_team_id=edit_team_id, editing_path_id=edit_path_id))


@router.post('/users')
def create_user(request: Request, username: str = Form(...), full_name: str = Form(...), password: str = Form(...), role_code: str = Form(...), team_id: str = Form('')):
    form_data = {'id': '', 'username': username, 'full_name': full_name, 'password': password, 'role_code': role_code, 'team_id': team_id}
    with access_service_scope(operation='admin.create_user') as service:
        auth_state = resolve_auth_state(request, service.repository.session)
        ensure_admin(auth_state.current_user)
        try:
            service.create_user(username=username, full_name=full_name, password=password, role_code=role_code, team_id=team_id, current_user=auth_state.current_user)
            return RedirectResponse(url='/admin/access-control?tab=users', status_code=status.HTTP_303_SEE_OTHER)
        except ValueError as exc:
            return templates.TemplateResponse(request=request, name='admin/access_control.html', context=build_access_context(service=service, current_user=auth_state.current_user, active_tab='users', errors=[str(exc)], form=form_data), status_code=status.HTTP_400_BAD_REQUEST)


@router.post('/users/{user_id}/update')
def update_user(request: Request, user_id: int, username: str = Form(...), full_name: str = Form(...), password: str = Form(''), role_code: str = Form(...), team_id: str = Form('')):
    form_data = {'id': str(user_id), 'username': username, 'full_name': full_name, 'password': '', 'role_code': role_code, 'team_id': team_id}
    with access_service_scope(operation='admin.update_user') as service:
        auth_state = resolve_auth_state(request, service.repository.session)
        ensure_admin(auth_state.current_user)
        try:
            service.update_user(user_id=str(user_id), username=username, full_name=full_name, password=password, role_code=role_code, team_id=team_id, current_user=auth_state.current_user)
            return RedirectResponse(url='/admin/access-control?tab=users', status_code=status.HTTP_303_SEE_OTHER)
        except ValueError as exc:
            return templates.TemplateResponse(request=request, name='admin/access_control.html', context=build_access_context(service=service, current_user=auth_state.current_user, active_tab='users', errors=[str(exc)], form=form_data, editing_user_id=user_id), status_code=status.HTTP_400_BAD_REQUEST)
