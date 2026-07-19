from __future__ import annotations

from contextlib import contextmanager

from fastapi import HTTPException, Request

from app.api.file_route_support import file_service_scope
from app.api.file_routes_overview_parts.settings_and_archive_parts.common import assert_file_write_request_freshness, record_file_audit_event


def parse_acting_user_id(raw_value: str | int | None) -> int | None:
    text = str(raw_value or '').strip()
    return int(text) if text.isdigit() else None


@contextmanager
def tb_service_user_file_scope(request: Request, file_id: int, acting_user_id: str | int | None, *, operation: str):
    with file_service_scope(operation=operation) as service:
        from importlib import import_module

        compat_module = import_module('app.api.files_runtime')
        parsed_acting_user_id = parse_acting_user_id(acting_user_id)
        current_user, effective_acting_user_id = compat_module.resolve_current_user(
            request,
            service.repository.session,
            parsed_acting_user_id,
        )
        engagement_file = service.get_file(file_id)
        if engagement_file is None:
            raise HTTPException(status_code=404, detail='الملف غير موجود')
        if not service.can_view_file(current_user, engagement_file):
            raise HTTPException(status_code=403, detail='لا تملك صلاحية تعديل هذا الملف.')
        yield service, current_user, effective_acting_user_id, engagement_file


def parse_header_row_number(raw_value: str | int | None) -> int | None:
    text = str(raw_value or '').strip()
    return int(text) if text.isdigit() else None
