from __future__ import annotations

from contextlib import contextmanager

from fastapi import HTTPException

from app.api.file_route_support import file_service_scope
from app.api.file_routes_overview_parts.settings_and_archive_parts.common import (
    assert_file_write_request_freshness,
    record_file_audit_event,
)
from ..shared import render_file_workspace


@contextmanager
def permitted_file_context_scope(request, file_id: int, acting_user_id_value: str = ''):
    with file_service_scope(operation='files.review.context') as service:
        from importlib import import_module

        compat_module = import_module('app.api.files_runtime')
        parsed_acting_user_id = int(acting_user_id_value) if acting_user_id_value.strip().isdigit() else None
        current_user, effective_acting_user_id = compat_module.resolve_current_user(request, service.repository.session, parsed_acting_user_id)
        engagement_file = service.get_file(file_id)
        if engagement_file is None:
            raise HTTPException(status_code=404, detail='الملف غير موجود')
        if not service.can_view_file(current_user, engagement_file):
            raise HTTPException(status_code=403, detail='لا تملك صلاحية الوصول إلى هذا الملف.')
        yield service, current_user, effective_acting_user_id, engagement_file


__all__ = ['permitted_file_context_scope', 'render_file_workspace', 'assert_file_write_request_freshness', 'record_file_audit_event']
