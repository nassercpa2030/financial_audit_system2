from __future__ import annotations

from fastapi import Query, Request

from app.api.file_route_support import file_service_scope
from app.core.session_auth import resolve_current_user
from app.api.file_routes_overview_parts.shared import render_file_workspace


def file_review_materiality_page(
    request: Request,
    file_id: int,
    note_row_uid: str | None = Query(default=None),
    acting_user_id: int | None = Query(default=None),
):
    with file_service_scope(operation='files.review.materiality_page') as service:
        current_user, effective_acting_user_id = resolve_current_user(request, service.repository.session, acting_user_id)
        return render_file_workspace(
            request,
            service,
            file_id=file_id,
            active_section='review',
            current_user=current_user,
            effective_acting_user_id=effective_acting_user_id,
            active_subpage_override='materiality',
        )


def file_review_scope_page(
    request: Request,
    file_id: int,
    note_row_uid: str | None = Query(default=None),
    acting_user_id: int | None = Query(default=None),
):
    with file_service_scope(operation='files.review.scope_page') as service:
        current_user, effective_acting_user_id = resolve_current_user(request, service.repository.session, acting_user_id)
        response = render_file_workspace(
            request,
            service,
            file_id=file_id,
            active_section='review',
            current_user=current_user,
            effective_acting_user_id=effective_acting_user_id,
            active_subpage_override='examination-scope',
        )
        if note_row_uid and hasattr(response, 'context'):
            response.context['note_row_uid'] = note_row_uid
        return response
