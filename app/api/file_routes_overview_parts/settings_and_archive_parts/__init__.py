"""Split handlers for file overview settings and archive routes."""

from .archive_actions import (
    archive_file_retention,
    download_file_archive_asset,
    file_archive_page,
    reopen_file_archive,
)
from .classification_redirects import (
    file_tab_settings_page,
    save_file_classification_path,
    toggle_file_classification_path,
)
from .profile_actions import (
    save_file_partners,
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
