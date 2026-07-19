from __future__ import annotations

from app.api.file_routes_trial_balance_parts.manual_rows import (
    add_trial_balance_manual_row,
    delete_trial_balance_manual_row,
    save_trial_balance_manual_row,
)
from app.api.file_routes_trial_balance_parts.mapping import (
    save_trial_balance_mapping,
    save_trial_balance_row_decision,
)
from app.api.file_routes_trial_balance_parts.upload_and_structure import (
    save_trial_balance_structure,
    upload_trial_balance,
)
from app.api.file_routes_trial_balance_parts.versions import activate_trial_balance_version

from .account_tabs import save_trial_balance_account_tabs
from .bulk_decisions import save_trial_balance_row_decisions_bulk
from .excel_import_export import export_standardized_model_excel, import_standardized_model_excel


def register_trial_balance_routes(router):
    router.add_api_route("/{file_id}/trial-balance", upload_trial_balance, methods=["POST"])
    router.add_api_route("/{file_id}/trial-balance/structure", save_trial_balance_structure, methods=["POST"])
    router.add_api_route("/{file_id}/trial-balance/mapping", save_trial_balance_mapping, methods=["POST"])
    router.add_api_route("/{file_id}/trial-balance/account-tabs", save_trial_balance_account_tabs, methods=["POST"])
    router.add_api_route("/{file_id}/mapping/import-standardized-excel", import_standardized_model_excel, methods=["POST"])
    router.add_api_route("/{file_id}/trial-balance/row-decision", save_trial_balance_row_decision, methods=["POST"])
    router.add_api_route("/{file_id}/trial-balance/row-decisions-bulk", save_trial_balance_row_decisions_bulk, methods=["POST"])
    router.add_api_route("/{file_id}/mapping/export-standardized-excel", export_standardized_model_excel, methods=["GET"])
    router.add_api_route("/{file_id}/trial-balance/manual-row/add", add_trial_balance_manual_row, methods=["POST"])
    router.add_api_route("/{file_id}/trial-balance/manual-row/save", save_trial_balance_manual_row, methods=["POST"])
    router.add_api_route("/{file_id}/trial-balance/manual-row/delete", delete_trial_balance_manual_row, methods=["POST"])
    router.add_api_route("/{file_id}/trial-balance/versions/{version_id}/activate", activate_trial_balance_version, methods=["POST"])
