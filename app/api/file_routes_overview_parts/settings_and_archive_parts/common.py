from __future__ import annotations

from contextlib import contextmanager

from fastapi import HTTPException, Request

from app.core.audit_trail import record_audit_event
from app.core.auth_guards import ensure_authenticated
from app.core.concurrency_guard import assert_entity_write_freshness, build_entity_concurrency_token
from app.core.session_auth import resolve_current_user
from app.api.file_route_support import file_service_scope


def parse_acting_user_id(raw_value: str | int | None) -> int | None:
    text = str(raw_value or '').strip()
    return int(text) if text.isdigit() else None


def assert_file_write_request_freshness(engagement_file, file_updated_at: str | None) -> str:
    return assert_entity_write_freshness(engagement_file, file_updated_at, entity_label='الملف')


def current_file_token(engagement_file) -> str:
    return build_entity_concurrency_token(engagement_file)


def record_file_audit_event(session, *, request: Request, current_user, engagement_file, action_key: str, summary: str, area_key: str = 'files', details: dict | None = None):
    return record_audit_event(
        session,
        area_key=area_key,
        action_key=action_key,
        summary=summary,
        request=request,
        current_user=current_user,
        engagement_file=engagement_file,
        details=details,
    )


@contextmanager
def service_user_and_file_scope(request: Request, file_id: int, acting_user_id: str | int | None, *, operation: str):
    with file_service_scope(operation=operation) as service:
        parsed_acting_user_id = parse_acting_user_id(acting_user_id)
        current_user, effective_acting_user_id = resolve_current_user(
            request,
            service.repository.session,
            parsed_acting_user_id,
        )
        auth_redirect = ensure_authenticated(current_user, next_url=f'/files/{file_id}')
        if auth_redirect is not None:
            yield service, current_user, effective_acting_user_id, None, auth_redirect
            return

        engagement_file = service.repository.get_by_id(
            file_id,
            organization_id=getattr(current_user, 'organization_id', None),
        )
        if engagement_file is None:
            raise HTTPException(status_code=404, detail='الملف غير موجود')
        if not service.can_view_file(current_user, engagement_file):
            raise HTTPException(status_code=403, detail='لا تملك صلاحية الوصول إلى هذا الملف.')
        yield service, current_user, effective_acting_user_id, engagement_file, None


def resolve_changed_by_label(current_user) -> str:
    return (
        getattr(current_user, 'full_name_ar', None)
        or getattr(current_user, 'name_ar', None)
        or getattr(current_user, 'username', None)
        or 'النظام'
    )
