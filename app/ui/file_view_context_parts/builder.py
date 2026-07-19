from __future__ import annotations

from .builder_parts.context_payload import build_context_payload
from .builder_parts.data_loaders import load_screen_data
from .builder_parts.state import build_screen_state


def build_file_detail_context(
    *,
    service,
    engagement_file,
    active_section: str,
    current_user,
    acting_user_id: int | None,
    errors: list[str] | None = None,
    success_message: str | None = None,
    selected_sheet_name: str | None = None,
    header_row_number: int | None = None,
    initial_tab: str = "columns",
    standardized_tab: str = "accounts",
    active_subpage_override: str | None = None,
) -> dict:
    state = build_screen_state(
        engagement_file=engagement_file,
        active_section=active_section,
        initial_tab=initial_tab,
        standardized_tab=standardized_tab,
        active_subpage_override=active_subpage_override,
        selected_sheet_name=selected_sheet_name,
        header_row_number=header_row_number,
    )
    loaded = load_screen_data(service=service, engagement_file=engagement_file, screen=state["screen"])
    context = build_context_payload(
        service=service,
        engagement_file=engagement_file,
        current_user=current_user,
        acting_user_id=acting_user_id,
        active_section=active_section,
        errors=errors,
        success_message=success_message,
        state=state,
        loaded=loaded,
    )
    if engagement_file.trial_balance_original_name and state["screen"].needs_tb_preview:
        try:
            context["tb_preview"] = service.get_trial_balance_preview(
                engagement_file,
                selected_sheet_name=selected_sheet_name,
                header_row_number=header_row_number,
            )
        except ValueError as exc:
            context["errors"] = [*context["errors"], str(exc)]
    return context
