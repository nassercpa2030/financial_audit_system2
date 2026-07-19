from __future__ import annotations

from dataclasses import dataclass

from fastapi import Request

from app.core.settings import settings
from app.models.access_control import User
from app.models.organization import Organization
from app.repositories.access_control_repository import AccessControlRepository

SESSION_USER_ID_KEY = "authenticated_user_id"
LEGACY_SESSION_USER_ID_KEYS = ("acting_user_id",)


@dataclass(slots=True)
class AuthState:
    current_user: User | None
    acting_user_id: int | None
    current_organization: Organization | None

    @property
    def organization_id(self) -> int | None:
        return self.current_organization.id if self.current_organization is not None else None

    @property
    def is_authenticated(self) -> bool:
        return self.current_user is not None


def _parse_user_id(value) -> int | None:
    if value is None:
        return None
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return None


def get_session_user_id(request: Request) -> int | None:
    primary = _parse_user_id(request.session.get(SESSION_USER_ID_KEY))
    if primary is not None:
        return primary
    for legacy_key in LEGACY_SESSION_USER_ID_KEYS:
        legacy_value = _parse_user_id(request.session.get(legacy_key))
        if legacy_value is not None:
            request.session[SESSION_USER_ID_KEY] = legacy_value
            request.session.pop(legacy_key, None)
            return legacy_value
    return None


def set_session_user_id(request: Request, user_id: int | None) -> None:
    if user_id is None:
        request.session.pop(SESSION_USER_ID_KEY, None)
        for legacy_key in LEGACY_SESSION_USER_ID_KEYS:
            request.session.pop(legacy_key, None)
    else:
        request.session[SESSION_USER_ID_KEY] = int(user_id)
        for legacy_key in LEGACY_SESSION_USER_ID_KEYS:
            request.session.pop(legacy_key, None)


def build_auth_state(current_user: User | None, acting_user_id: int | None = None) -> AuthState:
    current_org = getattr(current_user, "organization", None) if current_user is not None else None
    return AuthState(current_user=current_user, acting_user_id=acting_user_id, current_organization=current_org)


def _can_impersonate(current_user: User | None) -> bool:
    if current_user is None or current_user.role is None:
        return False
    return settings.APP_ENV == "development" and current_user.role.code == "system_admin"


def resolve_auth_state(request: Request, session, explicit_user_id: int | None = None) -> AuthState:
    repository = AccessControlRepository(session)
    session_user_id = get_session_user_id(request)
    if session_user_id is None:
        return AuthState(current_user=None, acting_user_id=None, current_organization=None)

    session_user = repository.get_user_by_id(session_user_id)
    if session_user is None or not bool(getattr(session_user, "is_active", True)):
        set_session_user_id(request, None)
        return AuthState(current_user=None, acting_user_id=None, current_organization=None)

    # Enhanced security validation for multi-company context
    if session_user.organization_id is None:
        raise ValueError("User must belong to an organization for access")

    effective_user = session_user
    effective_user_id = session_user.id
    
    # Enhanced organization context validation for impersonation
    if explicit_user_id is not None and explicit_user_id != session_user.id and _can_impersonate(session_user):
        # Ensure impersonation stays within same organization
        candidate = repository.get_user_by_id(explicit_user_id, organization_id=session_user.organization_id)
        if candidate is not None and bool(getattr(candidate, "is_active", True)):
            # Additional check: ensure candidate belongs to same organization
            if candidate.organization_id == session_user.organization_id:
                effective_user = candidate
                effective_user_id = candidate.id
            else:
                # Prevent cross-organization impersonation
                raise ValueError("Cross-organization access not permitted")

    return build_auth_state(effective_user, effective_user_id)


def resolve_current_user(request: Request, session, explicit_user_id: int | None = None):
    state = resolve_auth_state(request, session, explicit_user_id)
    return state.current_user, state.acting_user_id


def get_current_organization(request: Request, session, explicit_user_id: int | None = None) -> Organization | None:
    return resolve_auth_state(request, session, explicit_user_id).current_organization
