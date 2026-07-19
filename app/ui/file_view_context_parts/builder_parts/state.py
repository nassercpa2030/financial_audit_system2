from __future__ import annotations

from app.ui.file_navigation import subpage_key_from_state
from app.ui.file_screen_registry import get_screen_config
from ..navigation import _build_navigation


def build_screen_state(*, engagement_file, active_section: str, initial_tab: str, standardized_tab: str, active_subpage_override: str | None, selected_sheet_name: str | None, header_row_number: int | None):
    safe_initial_tab = initial_tab if initial_tab in {"columns", "exclusions"} else "columns"
    safe_standardized_tab = standardized_tab if standardized_tab in {"accounts", "exceptions", "results", "pivot", "statements", "opening-compare"} else "accounts"
    active_subpage = active_subpage_override or subpage_key_from_state(active_section, safe_initial_tab, safe_standardized_tab)
    screen = get_screen_config(active_subpage)
    navigation, current_group, current_item = _build_navigation(
        engagement_file,
        active_subpage=active_subpage,
        safe_initial_tab=safe_initial_tab,
        safe_standardized_tab=safe_standardized_tab,
        selected_sheet_name=selected_sheet_name,
        header_row_number=header_row_number,
    )
    return {
        "safe_initial_tab": safe_initial_tab,
        "safe_standardized_tab": safe_standardized_tab,
        "active_subpage": active_subpage,
        "screen": screen,
        "navigation": navigation,
        "current_group": current_group,
        "current_item": current_item,
    }
