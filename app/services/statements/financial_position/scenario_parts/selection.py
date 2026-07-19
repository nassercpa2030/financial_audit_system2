from __future__ import annotations

from .evaluation import BalanceSheetScenarioEvaluationMixin


class BalanceSheetScenarioSelectionMixin(BalanceSheetScenarioEvaluationMixin):
    def _select_best_scenario(self, scenarios: list[dict]) -> dict:
        return min(scenarios, key=lambda item: (self.to_float(item.get("score")), 0 if item.get("code") == "base" else 1))
