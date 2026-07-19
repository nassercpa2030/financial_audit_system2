"""Adjustment artifact download route extracted from file_routes_adjustments.py."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import FileResponse

from app.core.auth_guards import ensure_authenticated
from app.core.session_auth import resolve_current_user
from app.core.storage_paths import resolve_existing_upload_path

from ..file_route_support import file_service_scope

router = APIRouter()


@router.get('/{file_id}/adjustments/{entry_id}/download/{fmt}')
def download_adjustment_artifact(request: Request, file_id: int, entry_id: str, fmt: str, acting_user_id: int | None = Query(default=None)):
    with file_service_scope(operation='files.adjustments.download_artifact') as service:
        current_user, _effective_acting_user_id = resolve_current_user(request, service.repository.session, acting_user_id)
        auth_redirect = ensure_authenticated(current_user, next_url=f'/files/{file_id}/adjustments/working-adjustments')
        if auth_redirect is not None:
            return auth_redirect
        engagement_file = service.get_file(file_id)
        if engagement_file is None:
            raise HTTPException(status_code=404, detail='الملف غير موجود')
        if not service.can_view_file(current_user, engagement_file):
            raise HTTPException(status_code=403, detail='لا تملك صلاحية الوصول إلى هذا الملف.')
        entry = service.working_adjustment_service.get_entry(engagement_file, entry_id)
        if entry is None:
            raise HTTPException(status_code=404, detail='القيد غير موجود')
        key = 'pdf_relative_path' if fmt == 'pdf' else 'xlsx_relative_path'
        rel = str(entry.get(key) or '').strip()
        if not rel:
            raise HTTPException(status_code=404, detail='الملف المطلوب غير متوفر لهذا القيد.')
        path = resolve_existing_upload_path(rel, search_roots=[])
        if path is None or not path.exists():
            raise HTTPException(status_code=404, detail='الملف المرفق غير موجود على القرص.')
        media_type = 'application/pdf' if fmt == 'pdf' else 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        return FileResponse(path=str(path), filename=path.name, media_type=media_type)
