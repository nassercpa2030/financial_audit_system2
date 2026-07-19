from __future__ import annotations

from app.core.auth_guards import ensure_authenticated
from app.ui.file_navigation import build_file_subpage_url, subpage_key_from_state
from app.ui.file_view_context import get_common_file_context
from app.workflows.file_workflow import FileWorkflow
from ..shared import templates

__all__ = [
    'FileWorkflow',
    'build_file_subpage_url',
    'ensure_authenticated',
    'get_common_file_context',
    'subpage_key_from_state',
    'templates',
]


def get_compat_file_service():
    from importlib import import_module
    return import_module('app.api.files_runtime').get_file_service()


def file_service_scope(*, operation: str):
    from importlib import import_module
    return import_module('app.api.files_runtime').file_service_scope(operation=operation)


def resolve_compat_current_user(request, session, acting_user_id):
    from importlib import import_module
    return import_module('app.api.files_runtime').resolve_current_user(request, session, acting_user_id)
