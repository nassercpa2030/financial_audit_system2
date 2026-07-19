from __future__ import annotations

from .summary import BalanceSheetScenarioSummaryMixin


class BalanceSheetScenarioEvaluationMixin(BalanceSheetScenarioSummaryMixin):
    def _evaluate_scenario(
        self,
        sections: list[dict],
        *,
        code: str,
        label: str,
        retained_applied: bool,
        tax_liability_applied: bool,
        retained_amount: float,
        tax_liability_amount: float,
    ) -> dict:
        evaluated_sections = self._recalculate_sections(sections)
        summary = self._build_summary(evaluated_sections)
        return {
            "code": code,
            "label": label,
            "sections": evaluated_sections,
            "summary": summary,
            "retained_applied": retained_applied,
            "tax_liability_applied": tax_liability_applied,
            "retained_amount": retained_amount,
            "tax_liability_amount": tax_liability_amount,
            "score": abs(self.to_float(summary.get("equation_difference_value"))) + (abs(self.to_float(summary.get("opening_equation_difference_value"))) * 0.05),
        }
