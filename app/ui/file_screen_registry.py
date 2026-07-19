from __future__ import annotations

from dataclasses import dataclass, field


STANDARDIZED_MAPPING_JS_FILES = (
    "/static/js/standardized_chart/linked_dropdowns_parts/config.js",
    "/static/js/standardized_chart/linked_dropdowns_parts/row_state.js",
    "/static/js/standardized_chart/linked_dropdowns_parts/bootstrap.js",
    "/static/js/standardized_chart/linked_dropdowns.js",
    "/static/js/standardized_chart/bulk_actions_parts/controller.js",
    "/static/js/standardized_chart/bulk_actions.js",
    "/static/js/standardized_chart/validation_panel.js",
    "/static/js/files/standardized_mapping.js",
)


@dataclass(frozen=True)
class FileScreenConfig:
    key: str
    section: str
    template: str | None = None
    js_files: tuple[str, ...] = field(default_factory=tuple)
    needs_display_labels: bool = False
    needs_archive_summary: bool = False
    needs_partner_entries: bool = False
    needs_profile_options: bool = False
    needs_trial_balance_versions: bool = False
    needs_classification_memory: bool = False
    needs_standard_model: bool = False
    needs_statements_workspace: bool = False
    needs_reports_context: bool = False
    needs_review_materiality: bool = False
    needs_review_scope: bool = False
    needs_working_adjustments: bool = False
    needs_opening_comparison: bool = False
    needs_tb_preview: bool = False
    needs_audit_history: bool = False
    needs_report_library: bool = False


SCREEN_REGISTRY: dict[str, FileScreenConfig] = {
    "overview": FileScreenConfig(
        key="overview",
        section="overview",
        template="files/screens/file/overview.html",
        needs_display_labels=True,
        needs_archive_summary=True,
    ),
    "profile": FileScreenConfig(
        key="profile",
        section="overview",
        template="files/screens/file/profile.html",
        needs_display_labels=True,
        needs_profile_options=True,
    ),
    "partners": FileScreenConfig(
        key="partners",
        section="overview",
        template="files/screens/file/partners.html",
        js_files=("/static/js/files/partners.js",),
        needs_partner_entries=True,
    ),
    "assets": FileScreenConfig(
        key="assets",
        section="overview",
        template="files/screens/file/assets.html",
    ),
    "archive": FileScreenConfig(
        key="archive",
        section="overview",
        template="files/screens/file/archive.html",
        needs_archive_summary=True,
    ),
    "working-adjustments": FileScreenConfig(
        key="working-adjustments",
        section="adjustments",
        template="files/screens/adjustments/working_adjustments.html",
        needs_standard_model=True,
        needs_working_adjustments=True,
    ),
    "materiality": FileScreenConfig(
        key="materiality",
        section="review",
        template="files/screens/review/materiality.html",
        js_files=("/static/js/files/review_materiality.js",),
        needs_statements_workspace=True,
        needs_review_materiality=True,
    ),
    "examination-scope": FileScreenConfig(
        key="examination-scope",
        section="review",
        template="files/screens/review/examination_scope.html",
        js_files=("/static/js/files/review_scope.js",),
        needs_statements_workspace=True,
        needs_standard_model=True,
        needs_review_materiality=True,
        needs_review_scope=True,
    ),
    "upload": FileScreenConfig(key="upload", section="trial-balance", needs_trial_balance_versions=True, needs_tb_preview=True),
    "structure": FileScreenConfig(key="structure", section="trial-balance", needs_trial_balance_versions=True, needs_tb_preview=True),
    "columns": FileScreenConfig(key="columns", section="initial-analysis", needs_tb_preview=True),
    "rows": FileScreenConfig(key="rows", section="initial-analysis", needs_tb_preview=True),
    "exclusions": FileScreenConfig(key="exclusions", section="initial-analysis", needs_tb_preview=True),
    "accounts": FileScreenConfig(
        key="accounts",
        section="mapping",
        js_files=STANDARDIZED_MAPPING_JS_FILES,
        needs_standard_model=True,
        needs_classification_memory=True,
        needs_opening_comparison=True,
        needs_tb_preview=True,
    ),
    "exceptions": FileScreenConfig(
        key="exceptions",
        section="mapping",
        js_files=STANDARDIZED_MAPPING_JS_FILES,
        needs_standard_model=True,
        needs_classification_memory=True,
        needs_opening_comparison=True,
        needs_tb_preview=True,
    ),
    "results": FileScreenConfig(
        key="results",
        section="mapping",
        js_files=STANDARDIZED_MAPPING_JS_FILES,
        needs_standard_model=True,
        needs_classification_memory=True,
        needs_opening_comparison=True,
        needs_tb_preview=True,
    ),
    "pivot": FileScreenConfig(
        key="pivot",
        section="mapping",
        js_files=STANDARDIZED_MAPPING_JS_FILES,
        needs_standard_model=True,
        needs_classification_memory=True,
        needs_opening_comparison=True,
        needs_tb_preview=True,
    ),
    "profit-tab": FileScreenConfig(key="profit-tab", section="statements", needs_statements_workspace=True, needs_standard_model=True),
    "adjusted-profit": FileScreenConfig(key="adjusted-profit", section="statements", needs_statements_workspace=True, needs_standard_model=True),
    "balance-sheet": FileScreenConfig(key="balance-sheet", section="statements", needs_statements_workspace=True, needs_standard_model=True),
    "income-statement": FileScreenConfig(key="income-statement", section="statements", needs_statements_workspace=True, needs_standard_model=True),
    "equity-statement": FileScreenConfig(key="equity-statement", section="statements", needs_statements_workspace=True, needs_standard_model=True),
    "cash-flow": FileScreenConfig(key="cash-flow", section="statements", needs_statements_workspace=True, needs_standard_model=True),
    "financial-position-notes": FileScreenConfig(key="financial-position-notes", section="statements", needs_statements_workspace=True, needs_standard_model=True),
    "income-statement-notes": FileScreenConfig(key="income-statement-notes", section="statements", needs_statements_workspace=True, needs_standard_model=True),
    "fixed-assets-note": FileScreenConfig(key="fixed-assets-note", section="statements", needs_statements_workspace=True, needs_standard_model=True),
    "zakat-note": FileScreenConfig(key="zakat-note", section="statements", needs_statements_workspace=True, needs_standard_model=True),
    "report-settings": FileScreenConfig(key="report-settings", section="outputs", template="files/screens/outputs/report_settings.html", needs_report_library=True),
    "reports": FileScreenConfig(key="reports", section="outputs", needs_statements_workspace=True, needs_reports_context=True, needs_standard_model=True),
    "attachments": FileScreenConfig(key="attachments", section="outputs", needs_statements_workspace=True, needs_reports_context=True, needs_standard_model=True),
    "history": FileScreenConfig(key="history", section="notes", template="files/screens/file/history.html", js_files=("/static/js/files/audit_history.js",), needs_audit_history=True),
}


def get_screen_config(subpage_key: str) -> FileScreenConfig:
    return SCREEN_REGISTRY.get(subpage_key, FileScreenConfig(key=subpage_key, section="overview"))
