from __future__ import annotations

from fastapi import APIRouter

from app.api.files_config import FILES_PREFIX, FILES_TAGS
from app.api.file_routes_overview_parts.pages import (
    download_docx_report,
    download_odt_report,
    file_assets_page,
    file_attachments_page,
    file_history_page,
    file_initial_exclusions_page,
    file_initial_rows_page,
    file_mapping_page,
    file_overview_page,
    file_partners_page,
    file_profile_page,
    file_report_settings_page,
    file_reports_page,
    file_review_materiality_page,
    file_review_scope_page,
    file_tb_columns_page,
    file_tb_structure_page,
    file_tb_upload_page,
)
from app.api.file_routes_overview_parts.settings_and_archive import file_archive_page

router = APIRouter(prefix=FILES_PREFIX, tags=FILES_TAGS)
router.add_api_route("/{file_id}/overview", file_overview_page, methods=["GET"])
router.add_api_route("/{file_id}/profile", file_profile_page, methods=["GET"])
router.add_api_route("/{file_id}/partners", file_partners_page, methods=["GET"])
router.add_api_route("/{file_id}/assets", file_assets_page, methods=["GET"])
router.add_api_route("/{file_id}/archive", file_archive_page, methods=["GET"])
router.add_api_route("/{file_id}/trial-balance/upload", file_tb_upload_page, methods=["GET"])
router.add_api_route("/{file_id}/trial-balance/structure", file_tb_structure_page, methods=["GET"])
router.add_api_route("/{file_id}/trial-balance/columns", file_tb_columns_page, methods=["GET"])
router.add_api_route("/{file_id}/initial-analysis/rows", file_initial_rows_page, methods=["GET"])
router.add_api_route("/{file_id}/initial-analysis/exclusions", file_initial_exclusions_page, methods=["GET"])
router.add_api_route("/{file_id}/mapping/{mapping_page}", file_mapping_page, methods=["GET"])
router.add_api_route("/{file_id}/report-settings", file_report_settings_page, methods=["GET"])
router.add_api_route("/{file_id}/reports", file_reports_page, methods=["GET"])
router.add_api_route("/{file_id}/reports/download-odt", download_odt_report, methods=["GET"])
router.add_api_route("/{file_id}/reports/odt/download", download_odt_report, methods=["GET"])
router.add_api_route("/{file_id}/reports/docx/download", download_docx_report, methods=["GET"])
router.add_api_route("/{file_id}/attachments", file_attachments_page, methods=["GET"])
router.add_api_route("/{file_id}/history", file_history_page, methods=["GET"])
router.add_api_route("/{file_id}/review/materiality", file_review_materiality_page, methods=["GET"])
router.add_api_route("/{file_id}/review/examination-scope", file_review_scope_page, methods=["GET"])
