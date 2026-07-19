"""Admin team CRUD routes extracted from admin_routes.py."""
from __future__ import annotations

from fastapi import APIRouter, Form, Request, status
from fastapi.responses import RedirectResponse

from app.core.auth_guards import ensure_admin
from app.core.session_auth import resolve_auth_state

from .context import access_service_scope, build_access_context, templates

router = APIRouter()


@router.post('/teams')
def create_team(request: Request, name_ar: str = Form(...), code: str = Form(...), manager_user_id: str = Form('')):
    team_form = {'id': '', 'name_ar': name_ar, 'code': code, 'manager_user_id': manager_user_id, 'member_ids': []}
    with access_service_scope(operation='admin.create_team') as service:
        auth_state = resolve_auth_state(request, service.repository.session)
        ensure_admin(auth_state.current_user)
        try:
            service.create_team(name_ar=name_ar, code=code, manager_user_id=manager_user_id, current_user=auth_state.current_user)
            return RedirectResponse(url='/admin/access-control?tab=teams', status_code=status.HTTP_303_SEE_OTHER)
        except ValueError as exc:
            return templates.TemplateResponse(request=request, name='admin/access_control.html', context=build_access_context(service=service, current_user=auth_state.current_user, active_tab='teams', errors=[str(exc)], team_form=team_form), status_code=status.HTTP_400_BAD_REQUEST)


@router.post('/teams/{team_id}/update')
def update_team(request: Request, team_id: int, name_ar: str = Form(...), code: str = Form(...), manager_user_id: str = Form(''), member_ids: list[str] | None = Form(default=None)):
    team_form = {'id': str(team_id), 'name_ar': name_ar, 'code': code, 'manager_user_id': manager_user_id, 'member_ids': member_ids or []}
    with access_service_scope(operation='admin.update_team') as service:
        auth_state = resolve_auth_state(request, service.repository.session)
        ensure_admin(auth_state.current_user)
        try:
            service.update_team(team_id=str(team_id), name_ar=name_ar, code=code, manager_user_id=manager_user_id, member_ids=member_ids, current_user=auth_state.current_user)
            return RedirectResponse(url='/admin/access-control?tab=teams', status_code=status.HTTP_303_SEE_OTHER)
        except ValueError as exc:
            return templates.TemplateResponse(request=request, name='admin/access_control.html', context=build_access_context(service=service, current_user=auth_state.current_user, active_tab='teams', errors=[str(exc)], team_form=team_form, editing_team_id=team_id), status_code=status.HTTP_400_BAD_REQUEST)
