from __future__ import annotations

from copy import deepcopy
from typing import Any


class BalanceSheetBuildMixin:
    def build(
        self,
        standard_model: dict[str, Any] | None,
        notes_payload: dict[str, Any],
        income_statement_payload: dict[str, Any] | None = None,
        *,
        retained_method: str = "after_zakat_direct",
    ) -> dict[str, Any]:
        rows = (standard_model or {}).get("rows", []) if standard_model else []
        buckets, note_refs = self._collect_buckets(rows)
        base_sections = self._build_base_sections(buckets, note_refs)

        scenarios: list[dict[str, Any]] = []
        base_candidate = deepcopy(base_sections)
        self._collapse_retained_earnings_group(base_candidate)
        scenarios.append(
            self._evaluate_scenario(
                base_candidate,
                code="base",
                label="بدون تسوية ربط إضافية",
                retained_applied=False,
                tax_liability_applied=False,
                retained_amount=0.0,
                tax_liability_amount=0.0,
            )
        )

        retained_amount = 0.0
        tax_liability_amount = 0.0
        if income_statement_payload:
            summary = income_statement_payload.get("summary", {})
            retained_amount = float(summary.get("net_profit_value", 0.0))
            if retained_method == "before_zakat_with_zakat_liability":
                retained_amount = float(summary.get("profit_before_tax_value", 0.0))
                tax_liability_amount = float(summary.get("tax_charge_value", 0.0))

            if abs(retained_amount) > 1e-9:
                retained_candidate = deepcopy(base_sections)
                retained_applied = self._inject_retained_earnings(retained_candidate, retained_amount)
                self._collapse_retained_earnings_group(retained_candidate)
                scenarios.append(
                    self._evaluate_scenario(
                        retained_candidate,
                        code="retained-link",
                        label="ربط قائمة الدخل مع الأرباح المبقاة",
                        retained_applied=retained_applied,
                        tax_liability_applied=False,
                        retained_amount=retained_amount,
                        tax_liability_amount=0.0,
                    )
                )

                if retained_method == "before_zakat_with_zakat_liability":
                    retained_and_tax_candidate = deepcopy(base_sections)
                    retained_applied = self._inject_retained_earnings(retained_and_tax_candidate, retained_amount)
                    tax_applied = False
                    if not self._has_tax_liability_line(retained_and_tax_candidate):
                        tax_applied = self._inject_tax_liability(retained_and_tax_candidate, tax_liability_amount)
                    self._collapse_retained_earnings_group(retained_and_tax_candidate)
                    scenarios.append(
                        self._evaluate_scenario(
                            retained_and_tax_candidate,
                            code="retained-link-with-tax-liability",
                            label="ربط قائمة الدخل مع الأرباح المبقاة وإثبات التزام الضريبة/الزكاة",
                            retained_applied=retained_applied,
                            tax_liability_applied=tax_applied,
                            retained_amount=retained_amount,
                            tax_liability_amount=tax_liability_amount if tax_applied else 0.0,
                        )
                    )

        selected = self._select_best_scenario(scenarios)
        selected_summary = dict(selected["summary"])
        retained_hint = None
        if income_statement_payload:
            retained_hint = {
                "profit_before_tax": income_statement_payload.get("summary", {}).get("profit_before_tax") or "",
                "net_profit": income_statement_payload.get("summary", {}).get("net_profit") or "",
                "tax_charge": income_statement_payload.get("summary", {}).get("tax_charge") or "",
                "retained_method": retained_method,
                "selected_scenario": selected.get("label") or "",
                "selected_scenario_code": selected.get("code") or "",
                "retained_applied": bool(selected.get("retained_applied")),
                "tax_liability_applied": bool(selected.get("tax_liability_applied")),
                "retained_amount": self.format_signed_amount(self.to_float(selected.get("retained_amount"))),
                "tax_liability_amount": self.format_amount(self.to_float(selected.get("tax_liability_amount"))),
            }
        return {
            "available": bool(standard_model and standard_model.get("available")),
            "statement_name": "قائمة المركز المالي",
            "sections": selected["sections"],
            "summary": selected_summary,
            "retained_earnings_hint": retained_hint,
        }
