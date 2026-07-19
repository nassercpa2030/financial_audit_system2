from __future__ import annotations

from ..common import _build_display_labels, _empty_display_labels
from .audit_history import load_file_audit_history, load_latest_file_activity
from app.services.reporting.report_library_service import ReportLibraryService


def load_screen_data(*, service, engagement_file, screen):
    statements_workspace = service.get_statements_workspace(engagement_file) if screen.needs_statements_workspace else {"available": False}
    standard_model = service.get_trial_balance_standardized_model(engagement_file) if screen.needs_standard_model else {}
    display_labels = _build_display_labels(engagement_file) if (screen.needs_display_labels or screen.needs_profile_options) else _empty_display_labels()
    archive_summary = service.get_archive_summary(engagement_file) if screen.needs_archive_summary else {}
    partner_entries = service.get_partner_entries(engagement_file) if screen.needs_partner_entries else []
    review_materiality = service.review_service.get_materiality(engagement_file, statements_workspace=statements_workspace) if screen.needs_review_materiality else {}
    review_scope = service.review_service.build_scope_context(engagement_file, standard_model=standard_model, statements_workspace=statements_workspace) if screen.needs_review_scope else {}
    working_adjustments_context = service.working_adjustment_service.build_screen_context(engagement_file, standard_model=standard_model) if screen.needs_working_adjustments else {}
    reports_context = service.odt_export_service.build_reports_context(engagement_file, statements_workspace) if screen.needs_reports_context else {}
    opening_balance_comparison = service.get_opening_balance_comparison(engagement_file) if screen.needs_opening_comparison else {"available": False, "rows": [], "summary": {}}
    audit_history = load_file_audit_history(service.repository.session, engagement_file) if screen.needs_audit_history else {"available": False, "events": [], "summary_cards": [], "area_options": [], "action_options": [], "latest_event": None}
    report_library_context = ReportLibraryService(service.repository.session).build_context(engagement_file) if screen.needs_report_library else None
    latest_activity = load_latest_file_activity(service.repository.session, engagement_file)
    return {
        "statements_workspace": statements_workspace,
        "standard_model": standard_model,
        "display_labels": display_labels,
        "archive_summary": archive_summary,
        "partner_entries": partner_entries,
        "review_materiality": review_materiality,
        "review_scope": review_scope,
        "working_adjustments_context": working_adjustments_context,
        "reports_context": reports_context,
        "opening_balance_comparison": opening_balance_comparison,
        "audit_history": audit_history,
        "report_library_context": report_library_context,
        "latest_activity": latest_activity,
    }
