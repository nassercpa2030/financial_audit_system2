from __future__ import annotations

from fastapi import APIRouter

from app.api.files_config import FILES_PREFIX, FILES_TAGS
from app.api.file_routes_overview_parts.settings_and_archive import (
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

router = APIRouter(prefix=FILES_PREFIX, tags=FILES_TAGS)
router.add_api_route("/{file_id}/partners", save_file_partners, methods=["POST"])
router.add_api_route("/{file_id}/settings/tab", file_tab_settings_page, methods=["GET"])
router.add_api_route("/{file_id}/settings/classification-path", save_file_classification_path, methods=["POST"])
router.add_api_route("/{file_id}/settings/classification-path/{path_id}/toggle", toggle_file_classification_path, methods=["POST"])
router.add_api_route("/{file_id}/settings/comparison-visibility", update_file_comparison_visibility, methods=["POST"])
router.add_api_route("/{file_id}/settings/reporting-profile", update_file_reporting_profile, methods=["POST"])
router.add_api_route("/{file_id}/archive-retention", archive_file_retention, methods=["POST"])
router.add_api_route("/{file_id}/reopen-archive", reopen_file_archive, methods=["POST"])
router.add_api_route("/{file_id}/archive/download/{asset_key}", download_file_archive_asset, methods=["GET"])
