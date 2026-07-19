"""Compatibility wrapper for difference entry helpers."""
from __future__ import annotations

from app.services.working_adjustments.difference_entry_parts.entries import (
    approve_difference_entry,
    build_screen_context,
    create_manual_entry,
    ensure_difference_entries,
    ensure_difference_entry,
)
from app.services.working_adjustments.difference_entry_parts.suggestions import (
    _build_difference_lines,
    _find_active_difference_entry,
    _suggest_account_adjustment_lines,
)


class WorkingAdjustmentDifferenceEntriesMixin:
    _find_active_difference_entry = _find_active_difference_entry
    _suggest_account_adjustment_lines = _suggest_account_adjustment_lines
    _build_difference_lines = _build_difference_lines
    ensure_difference_entries = ensure_difference_entries
    ensure_difference_entry = ensure_difference_entry
    approve_difference_entry = approve_difference_entry
    create_manual_entry = create_manual_entry
    build_screen_context = build_screen_context
