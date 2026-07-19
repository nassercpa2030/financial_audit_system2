from __future__ import annotations

from typing import Any


class StandardizedModelOutputAssemblyMixin:
    def _build_standardized_model_outputs(self, *, standardized_rows: list[dict[str, Any]], totals: dict[str, float]) -> dict[str, Any]:
        totals_payload = {key: self._format_numeric_value(value) for key, value in totals.items()}
        phase_balances = {
            "opening": self._build_phase_balance(totals["opening_debit"], totals["opening_credit"], "الرصيد الافتتاحي"),
            "period": self._build_phase_balance(totals["period_debit"], totals["period_credit"], "حركات الفترة"),
            "closing": self._build_phase_balance(totals["closing_debit"], totals["closing_credit"], "الرصيد الختامي"),
        }
        closing_balance_info = phase_balances["closing"]
        grouped, hierarchy_grouped = self._group_standardized_rows(standardized_rows)
        pivot_rows, pivot_summary = self._build_standardized_pivot_rows(hierarchy_grouped)
        categorized_results = self._build_standardized_categorized_results(grouped)
        unclassified_rows = self._build_standardized_unclassified_rows(standardized_rows)
        preview_rows = self._build_standardized_preview_rows(standardized_rows)
        export_rows = self._build_standardized_export_rows(standardized_rows)
        preliminary_statements = self._build_preliminary_statements(hierarchy_grouped)
        balance_validation = self.trial_balance_validation_service.validate_rows(standardized_rows)
        readiness = self.readiness_service.build_standardized_model_readiness(standardized_rows, balance_validation=balance_validation)
        return {
            "totals_payload": totals_payload,
            "phase_balances": phase_balances,
            "closing_balance_info": closing_balance_info,
            "grouped": grouped,
            "hierarchy_grouped": hierarchy_grouped,
            "pivot_rows": pivot_rows,
            "pivot_summary": pivot_summary,
            "categorized_results": categorized_results,
            "unclassified_rows": unclassified_rows,
            "preview_rows": preview_rows,
            "export_rows": export_rows,
            "preliminary_statements": preliminary_statements,
            "balance_validation": balance_validation,
            "readiness": readiness,
        }
