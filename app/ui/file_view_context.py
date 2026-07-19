"""Compatibility wrapper for file detail context helpers."""
from __future__ import annotations

from app.ui.file_view_context_parts.builder import build_file_detail_context
from app.ui.file_view_context_parts.common import (
    PROFILE_SELECT_OPTIONS,
    ZAKAT_PERIOD_MODE_LABELS,
    get_available_users,
    get_common_file_context,
    get_visibility_scope_label,
)

__all__ = [
    "PROFILE_SELECT_OPTIONS",
    "ZAKAT_PERIOD_MODE_LABELS",
    "build_file_detail_context",
    "get_available_users",
    "get_common_file_context",
    "get_visibility_scope_label",
]
