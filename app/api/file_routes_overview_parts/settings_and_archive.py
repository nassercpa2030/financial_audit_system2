"""Compatibility wrapper for overview settings and archive handlers."""
from __future__ import annotations

from app.api.file_routes_overview_parts.settings_and_archive_parts import (
    archive_file_retention,
    download_file_archive_asset,
    file_archive_page,
    file_tab_settings_page,
    reopen_file_archive,
    save_file_classification_path,
    save_file_partners,
    toggle_file_classification_path,
    update_file_comparison_visibility,
    update_file_reporting_profile,
)

__all__ = [
    "archive_file_retention",
    "download_file_archive_asset",
    "file_archive_page",
    "file_tab_settings_page",
    "reopen_file_archive",
    "save_file_classification_path",
    "save_file_partners",
    "toggle_file_classification_path",
    "update_file_comparison_visibility",
    "update_file_reporting_profile",
]
