"""Adjustment page rendering route extracted from file_routes_adjustments.py."""
from __future__ import annotations

from fastapi import APIRouter, Query, Request

from app.core.session_auth import resolve_current_user

from ..file_route_support import file_service_scope
from ..files_runtime import render_file_workspace

router = APIRouter()


@router.get('/{file_id}/adjustments/working-adjustments')
def file_working_adjustments_page(request: Request, file_id: int, acting_user_id: int | None = Query(default=None)):
    with file_service_scope(operation='files.adjustments.page') as service:
        current_user, effective_acting_user_id = resolve_current_user(request, service.repository.session, acting_user_id)
        return render_file_workspace(
            request,
            service,
            file_id=file_id,
            active_section='adjustments',
            current_user=current_user,
            effective_acting_user_id=effective_acting_user_id,
            active_subpage_override='working-adjustments',
        )
