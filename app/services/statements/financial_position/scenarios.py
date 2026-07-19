from __future__ import annotations

from .scenario_parts.selection import BalanceSheetScenarioSelectionMixin


class BalanceSheetScenarioMixin(BalanceSheetScenarioSelectionMixin):
    """Compatibility wrapper for financial position scenario helpers."""
