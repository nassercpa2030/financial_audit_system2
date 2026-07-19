from __future__ import annotations

from app.workflows.file_workflow import FileWorkflow
from ..common import PROFILE_SELECT_OPTIONS, get_common_file_context


def build_context_payload(*, service, engagement_file, current_user, acting_user_id, active_section: str, errors, success_message, state: dict, loaded: dict) -> dict:
    screen = state["screen"]
    partner_entries = loaded["partner_entries"]
    partner_total_ratio = sum(float(item.get("ratio", 0) or 0) for item in partner_entries)
    context = {
        "file": engagement_file,
        "status_label": FileWorkflow.get_status_label(engagement_file),
        "active_section": active_section,
        "active_subpage": state["active_subpage"],
        "errors": errors or [],
        "success_message": success_message,
        "tb_preview": None,
        "initial_tab": state["safe_initial_tab"],
        "standardized_tab": state["safe_standardized_tab"],
        "page_title": state["current_item"]["label"] if state["current_item"] else "الملف",
        "content_template": screen.template,
        "screen_js_files": list(screen.js_files),
        "file_navigation": state["navigation"],
        "active_nav_group": state["current_group"],
        "active_nav_item": state["current_item"],
        "display_labels": loaded["display_labels"],
        "archive_summary": loaded["archive_summary"],
        "partner_entries": partner_entries,
        "partner_total_ratio": partner_total_ratio,
        "partner_total_ratio_display": f"{partner_total_ratio:g}",
        "partner_total_is_valid": abs(partner_total_ratio - 100.0) < 0.0001 if partner_entries else False,
        "trial_balance_versions": service.list_trial_balance_versions(engagement_file.id) if screen.needs_trial_balance_versions else [],
        "trial_balance_carry_forward_summary": service.get_current_version_carry_forward_summary(engagement_file) if screen.needs_trial_balance_versions else None,
        "classification_memory_summary": service.get_classification_memory_summary(engagement_file) if screen.needs_classification_memory else {},
        "statements_workspace": loaded["statements_workspace"],
        "standard_model": loaded["standard_model"],
        "review_materiality": loaded["review_materiality"],
        "review_scope": loaded["review_scope"],
        "working_adjustments_context": loaded["working_adjustments_context"],
        "reports_context": loaded["reports_context"],
        "opening_balance_comparison": loaded["opening_balance_comparison"],
        "audit_history": loaded["audit_history"],
        "latest_activity": loaded["latest_activity"],
        "report_library_context": loaded["report_library_context"],
        **get_common_file_context(service, current_user, acting_user_id, include_reference_lists=False),
    }
    if screen.needs_profile_options:
        context.update({key: factory() for key, factory in PROFILE_SELECT_OPTIONS.items()})
    return context
