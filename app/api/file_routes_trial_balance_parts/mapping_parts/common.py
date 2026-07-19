from __future__ import annotations

from contextlib import contextmanager
from urllib.parse import quote

from fastapi import HTTPException
from fastapi.responses import FileResponse, PlainTextResponse, RedirectResponse

from app.ui.file_view_context import build_file_detail_context
from app.api.file_routes_overview_parts.settings_and_archive_parts.common import assert_file_write_request_freshness, record_file_audit_event
from app.api.file_route_support import build_redirect_to_subpage, file_service_scope
from ..shared import templates


@contextmanager
def mapping_context_scope(request, file_id: int, acting_user_id_value: str | int | None = ''):
    with file_service_scope(operation='files.mapping.context') as service:
        from importlib import import_module

        compat_module = import_module('app.api.files_runtime')
        if isinstance(acting_user_id_value, int):
            parsed_acting_user_id = acting_user_id_value
        else:
            parsed_acting_user_id = int(acting_user_id_value) if str(acting_user_id_value or '').strip().isdigit() else None
        current_user, effective_acting_user_id = compat_module.resolve_current_user(request, service.repository.session, parsed_acting_user_id)
        engagement_file = service.get_file(file_id)
        if engagement_file is None:
            raise HTTPException(status_code=404, detail='الملف غير موجود')
        if not service.can_view_file(current_user, engagement_file):
            raise HTTPException(status_code=403, detail='لا تملك صلاحية تعديل هذا الملف.')
        yield service, current_user, effective_acting_user_id, engagement_file


__all__ = [
    'FileResponse',
    'PlainTextResponse',
    'RedirectResponse',
    'build_file_detail_context',
    'build_redirect_to_subpage',
    'mapping_context_scope',
    'quote',
    'templates',
    'assert_file_write_request_freshness',
    'record_file_audit_event',
]
