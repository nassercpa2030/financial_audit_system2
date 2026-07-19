from __future__ import annotations

from app.api.file_route_support import file_service_scope, get_file_service
from app.api.file_routes_overview_parts.shared import render_file_workspace, templates
from app.core.session_auth import resolve_current_user

__all__ = [
    "file_service_scope",
    "get_file_service",
    "render_file_workspace",
    "resolve_current_user",
    "templates",
]
