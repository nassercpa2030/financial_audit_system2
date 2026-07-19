from __future__ import annotations

from contextlib import contextmanager

from fastapi import APIRouter, Form, Query, Request, status
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from app.core.auth_guards import ensure_authenticated
from app.core.database import SessionLocal
from app.core.runtime_safety import managed_service
from app.core.session_auth import resolve_current_user
from app.repositories.access_control_repository import AccessControlRepository
from app.repositories.client_repository import ClientRepository
from app.services.client_service import ClientService
from app.workflows.file_workflow import FileWorkflow

router = APIRouter(prefix='/clients', tags=['clients'])
templates = Jinja2Templates(directory='templates')


def get_client_service() -> ClientService:
    session = SessionLocal()
    return ClientService(ClientRepository(session), AccessControlRepository(session))


@contextmanager
def client_service_scope(*, operation: str):
    with managed_service(get_client_service, operation=operation) as service:
        yield service


def build_context(*, service: ClientService, current_user, acting_user_id, errors=None, success_message=None, form=None, editing_client_id=None):
    if editing_client_id and form is None:
        client = service.get_client(editing_client_id)
        if client is not None:
            form = service.get_form_data(client)
    return {
        'clients': service.list_clients(current_user=current_user),
        'teams': service.list_teams(current_user=current_user),
        'form': form or service.get_form_defaults(),
        'errors': errors or [],
        'success_message': success_message,
        'editing_client_id': editing_client_id,
        'current_user': current_user,
        'acting_user_id': acting_user_id,
    }


@router.get('/')
def list_clients(request: Request, acting_user_id: int | None = Query(default=None), edit_client_id: int | None = Query(default=None)):
    with client_service_scope(operation='clients.list') as service:
        current_user, effective_acting_user_id = resolve_current_user(request, service.repository.session, acting_user_id)
        auth_redirect = ensure_authenticated(current_user, next_url='/clients/')
        if auth_redirect is not None:
            return auth_redirect
        return templates.TemplateResponse(
            request=request,
            name='clients/list.html',
            context=build_context(service=service, current_user=current_user, acting_user_id=effective_acting_user_id, editing_client_id=edit_client_id),
        )


@router.post('/')
def create_client(request: Request, name_ar: str = Form(...), unified_number: str = Form(...), phone: str = Form(''), audit_team_id: str = Form(''), acting_user_id: str = Form('')):
    parsed_user_id = int(acting_user_id) if acting_user_id.strip().isdigit() else None
    with client_service_scope(operation='clients.create') as service:
        current_user, effective_acting_user_id = resolve_current_user(request, service.repository.session, parsed_user_id)
        auth_redirect = ensure_authenticated(current_user, next_url='/clients/')
        if auth_redirect is not None:
            return auth_redirect
        form = {'id': '', 'name_ar': name_ar, 'unified_number': unified_number, 'phone': phone, 'audit_team_id': audit_team_id}
        try:
            service.create_client(name_ar=name_ar, unified_number=unified_number, phone=phone, audit_team_id=audit_team_id, current_user=current_user)
            return RedirectResponse(url='/clients/', status_code=status.HTTP_303_SEE_OTHER)
        except ValueError as exc:
            return templates.TemplateResponse(request=request, name='clients/list.html', context=build_context(service=service, current_user=current_user, acting_user_id=effective_acting_user_id, errors=[str(exc)], form=form), status_code=status.HTTP_400_BAD_REQUEST)


@router.post('/{client_id}/update')
def update_client(request: Request, client_id: int, name_ar: str = Form(...), unified_number: str = Form(...), phone: str = Form(''), audit_team_id: str = Form(''), acting_user_id: str = Form('')):
    parsed_user_id = int(acting_user_id) if acting_user_id.strip().isdigit() else None
    with client_service_scope(operation='clients.update') as service:
        current_user, effective_acting_user_id = resolve_current_user(request, service.repository.session, parsed_user_id)
        auth_redirect = ensure_authenticated(current_user, next_url='/clients/')
        if auth_redirect is not None:
            return auth_redirect
        form = {'id': str(client_id), 'name_ar': name_ar, 'unified_number': unified_number, 'phone': phone, 'audit_team_id': audit_team_id}
        try:
            service.update_client(client_id=str(client_id), name_ar=name_ar, unified_number=unified_number, phone=phone, audit_team_id=audit_team_id, current_user=current_user)
            return RedirectResponse(url='/clients/', status_code=status.HTTP_303_SEE_OTHER)
        except ValueError as exc:
            return templates.TemplateResponse(request=request, name='clients/list.html', context=build_context(service=service, current_user=current_user, acting_user_id=effective_acting_user_id, errors=[str(exc)], form=form, editing_client_id=client_id), status_code=status.HTTP_400_BAD_REQUEST)


@router.get('/{client_id}')
def client_detail(request: Request, client_id: int, acting_user_id: int | None = Query(default=None)):
    with client_service_scope(operation='clients.detail') as service:
        current_user, effective_acting_user_id = resolve_current_user(request, service.repository.session, acting_user_id)
        auth_redirect = ensure_authenticated(current_user, next_url=f'/clients/{client_id}')
        if auth_redirect is not None:
            return auth_redirect
        client = service.get_client(client_id, current_user=current_user)
        if client is None:
            return RedirectResponse(url='/clients/', status_code=status.HTTP_303_SEE_OTHER)
        files = sorted([item for item in client.files if getattr(item, 'organization_id', None) == getattr(current_user, 'organization_id', None) or getattr(current_user, 'organization_id', None) is None], key=lambda item: (item.created_at, item.id), reverse=True)
        return templates.TemplateResponse(
            request=request,
            name='clients/detail.html',
            context={'client': client, 'files': files, 'workflow': FileWorkflow, 'current_user': current_user, 'acting_user_id': effective_acting_user_id},
        )
