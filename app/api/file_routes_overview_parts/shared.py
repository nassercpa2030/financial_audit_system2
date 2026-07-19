from __future__ import annotations

from datetime import datetime
from pathlib import Path
from urllib.parse import unquote

from fastapi import APIRouter, HTTPException, Request
from fastapi.templating import Jinja2Templates

from app.core.auth_guards import ensure_authenticated
from app.ui.file_view_context import build_file_detail_context

router = APIRouter(prefix="/files", tags=["files"])
templates = Jinja2Templates(directory="templates")

def render_file_workspace(
    request: Request,
    service,
    *,
    file_id: int,
    active_section: str,
    current_user,
    effective_acting_user_id: int | None,
    sheet_name: str | None = None,
    header_row_number: int | None = None,
    initial_tab: str = "columns",
    standardized_tab: str = "accounts",
    success_message: str | None = None,
    errors: list[str] | None = None,
    active_subpage_override: str | None = None,
):
    auth_redirect = ensure_authenticated(current_user, next_url=f"/files/{file_id}")
    if auth_redirect is not None:
        return auth_redirect
    engagement_file = service.repository.get_by_id(file_id, organization_id=getattr(current_user, "organization_id", None))
    if engagement_file is None:
        raise HTTPException(status_code=404, detail="الملف غير موجود")
    if not service.can_view_file(current_user, engagement_file):
        raise HTTPException(status_code=403, detail="لا تملك صلاحية الوصول إلى هذا الملف.")
    conflict_message = unquote(request.query_params.get('conflict_message', '')).strip()
    context = build_file_detail_context(
        service=service,
        engagement_file=engagement_file,
        active_section=active_section,
        current_user=current_user,
        acting_user_id=effective_acting_user_id,
        selected_sheet_name=sheet_name,
        header_row_number=header_row_number,
        initial_tab=initial_tab,
        standardized_tab=standardized_tab,
        success_message=success_message,
        errors=errors,
        active_subpage_override=active_subpage_override,
    )
    if conflict_message:
        context['conflict_message'] = conflict_message
        context['conflict_refresh_url'] = request.url.path
        if request.url.query and 'conflict_message=' not in request.url.query:
            context['conflict_refresh_url'] = str(request.url)
    else:
        context['conflict_message'] = ''
        context['conflict_refresh_url'] = str(request.url)
    return templates.TemplateResponse(request=request, name="files/detail.html", context=context)
