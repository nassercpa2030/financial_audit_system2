from __future__ import annotations

from typing import Any


def build_screen_context(self, engagement_file, *, standard_model: dict[str, Any] | None = None) -> dict[str, Any]:
    auto_entries = self.ensure_difference_entries(engagement_file, standard_model)
    entries = self.list_entries(engagement_file)
    account_options = self._build_account_options(standard_model)
    grouped_entries = {
        "opening": [entry for entry in entries if str(entry.get("balance_layer")) == "opening"],
        "movement": [entry for entry in entries if str(entry.get("balance_layer")) != "opening"],
    }
    return {
        "entries": entries,
        "entries_by_layer": grouped_entries,
        "auto_difference_entries": auto_entries,
        "auto_difference_entry": auto_entries[0] if auto_entries else None,
        "account_options": account_options,
        "has_entries": bool(entries),
        "phase_balances": (standard_model or {}).get("phase_balances") or {},
        "totals": (standard_model or {}).get("totals") or {},
    }
