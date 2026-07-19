"""Shared helpers for admin routes: service factory and context builder."""
from __future__ import annotations

from contextlib import contextmanager

from fastapi.templating import Jinja2Templates

from app.core.database import SessionLocal
from app.core.runtime_safety import managed_service
from app.repositories.access_control_repository import AccessControlRepository
from app.services.access_control_service import AccessControlService

templates = Jinja2Templates(directory='templates')


def get_access_service() -> AccessControlService:
    session = SessionLocal()
    repository = AccessControlRepository(session)
    return AccessControlService(repository)



@contextmanager
def access_service_scope(*, operation: str):
    with managed_service(get_access_service, operation=operation) as service:
        yield service

def build_access_context(
    *,
    service: AccessControlService,
    current_user=None,
    active_tab: str = 'users',
    errors: list[str] | None = None,
    success_message: str | None = None,
    form: dict | None = None,
    team_form: dict | None = None,
    editing_user_id: int | None = None,
    editing_team_id: int | None = None,
    editing_path_id: int | None = None,
    classification_form: dict | None = None,
) -> dict:
    roles = service.list_roles()
    users = service.list_users(current_user=current_user)
    teams = service.list_teams(current_user=current_user)

    if editing_user_id and form is None:
        editing_user = service.get_user_for_edit(editing_user_id, current_user=current_user)
        if editing_user is not None:
            form = service.get_user_form_data(editing_user)

    if editing_team_id and team_form is None:
        editing_team = service.get_team_for_edit(editing_team_id, current_user=current_user)
        if editing_team is not None:
            team_form = service.get_team_form_data(editing_team)

    if editing_path_id and classification_form is None:
        editing_path = service.get_classification_path_for_edit(editing_path_id)
        if editing_path is not None:
            classification_form = service.get_classification_form_data(editing_path)

    return {
        'active_tab': active_tab if active_tab in {'users', 'permissions', 'teams', 'classification'} else 'users',
        'roles': roles,
        'users': users,
        'teams': teams,
        'permission_groups': service.get_permission_groups(),
        'role_matrix': service.get_roles_with_permissions_matrix(),
        'errors': errors or [],
        'success_message': success_message,
        'user_form': form or service.get_user_form_defaults(),
        'team_form': team_form or service.get_team_form_defaults(),
        'manager_candidates': service.get_manager_candidates(current_user=current_user),
        'editing_user_id': editing_user_id,
        'editing_team_id': editing_team_id,
        'classification_paths': service.list_classification_paths(),
        'classification_statement_options': service.get_classification_statement_options(),
        'classification_form': classification_form or service.get_classification_form_defaults(),
        'editing_path_id': editing_path_id,
        'current_user': current_user,
        'current_organization': getattr(current_user, 'organization', None),
    }
