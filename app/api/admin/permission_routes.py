"""Admin role-permission update routes extracted from admin_routes.py."""
from __future__ import annotations

from fastapi import APIRouter, Form, Request, status
from fastapi.responses import RedirectResponse

from app.core.auth_guards import ensure_admin
from app.core.session_auth import resolve_auth_state

from .context import access_service_scope, build_access_context, templates

router = APIRouter()


@router.post('/roles/{role_code}/permissions')
def update_role_permissions(request: Request, role_code: str, permission_codes: list[str] | None = Form(default=None)):
    with access_service_scope(operation='admin.update_role_permissions') as service:
        auth_state = resolve_auth_state(request, service.repository.session)
        ensure_admin(auth_state.current_user)
        try:
            service.update_role_permissions(role_code=role_code, selected_permission_codes=set(permission_codes or []))
            return RedirectResponse(url='/admin/access-control?tab=permissions', status_code=status.HTTP_303_SEE_OTHER)
        except ValueError as exc:
            return templates.TemplateResponse(request=request, name='admin/access_control.html', context=build_access_context(service=service, current_user=auth_state.current_user, active_tab='permissions', errors=[str(exc)]), status_code=status.HTTP_400_BAD_REQUEST)
