from __future__ import annotations

from .config import SECTION_FALLBACK_SUBPAGE


def subpage_key_from_state(active_section: str, initial_tab: str, standardized_tab: str) -> str:
    if active_section == "initial-analysis":
        return "exclusions" if initial_tab == "exclusions" else "rows"
    if active_section == "mapping":
        if standardized_tab == "statements":
            return "balance-sheet"
        if standardized_tab in {"accounts", "exceptions", "results", "pivot"}:
            return standardized_tab
        return "accounts"
    if active_section == "review":
        return "materiality"
    return SECTION_FALLBACK_SUBPAGE.get(active_section, "overview")
