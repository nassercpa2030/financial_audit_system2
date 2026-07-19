from __future__ import annotations

import json
from typing import Any

from app.core.public_codes import assign_public_code
from app.core.runtime_safety import managed_write, persist_entity
from app.models.audit_log import AuditEvent


def _json_or_none(payload: dict[str, Any] | None) -> str | None:
    if not payload:
        return None
    return json.dumps(payload, ensure_ascii=False, default=str)


def record_audit_event(
    session,
    *,
    area_key: str,
    action_key: str,
    summary: str,
    request=None,
    current_user=None,
    engagement_file=None,
    organization_id: int | None = None,
    details: dict[str, Any] | None = None,
) -> AuditEvent:
    resolved_org_id = organization_id
    if resolved_org_id is None:
        resolved_org_id = getattr(current_user, 'organization_id', None) or getattr(engagement_file, 'organization_id', None)
    event = AuditEvent(
        organization_id=resolved_org_id,
        user_id=getattr(current_user, 'id', None),
        engagement_file_id=getattr(engagement_file, 'id', None),
        file_public_code=getattr(engagement_file, 'public_code', None),
        area_key=area_key,
        action_key=action_key,
        summary=summary,
        details_json=_json_or_none(details),
        request_method=getattr(request, 'method', None),
        request_path=str(getattr(getattr(request, 'url', None), 'path', '') or None),
    )
    with managed_write(session, operation=f'audit.{area_key}.{action_key}'):
        return persist_entity(session, event, assign_public_code_fn=assign_public_code)
