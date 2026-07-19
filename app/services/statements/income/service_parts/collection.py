from __future__ import annotations

from collections import defaultdict
from typing import Any

from ..classification import classify_income_row


class IncomeStatementCollectionMixin:
    TAX_LABELS = {
        "zakat": ("الربح قبل الزكاة", "الزكاة الشرعية", "صافي الربح / الخسارة بعد الزكاة"),
        "income_tax": ("الربح قبل ضريبة الدخل", "ضريبة الدخل", "صافي الربح / الخسارة بعد ضريبة الدخل"),
        "mixed": ("الربح قبل الزكاة وضريبة الدخل", "الزكاة وضريبة الدخل", "صافي الربح / الخسارة بعد الزكاة والضريبة"),
        "withholding_only": ("الربح قبل الضرائب", "ضرائب مرتبطة بالفترة", "صافي الربح / الخسارة بعد الضرائب"),
        "none": ("الربح قبل التسويات الضريبية", "تسويات ضريبية", "صافي الربح / الخسارة"),
    }

    def _amount_pair(self, row: dict[str, Any]) -> tuple[float, float]:
        opening_balance = abs(self.to_float(row.get("opening_balance")))
        if abs(opening_balance) < 1e-9:
            opening_balance = abs(self.to_float(row.get("opening_debit")) - self.to_float(row.get("opening_credit")))
        closing_balance = abs(self.to_float(row.get("closing_balance")))
        if abs(closing_balance) < 1e-9:
            closing_balance = abs(self.to_float(row.get("closing_debit")) - self.to_float(row.get("closing_credit")))
        return opening_balance, closing_balance

    def _tax_labels(self, tax_profile: str) -> tuple[str, str, str]:
        return self.TAX_LABELS.get((tax_profile or "").strip(), self.TAX_LABELS["zakat"])

    def _collect_classified_lines(self, rows: list[dict[str, Any]]) -> dict[str, dict[str, dict[str, Any]]]:
        buckets: dict[str, dict[str, dict[str, Any]]] = defaultdict(
            lambda: defaultdict(lambda: {"opening": 0.0, "closing": 0.0, "main": "", "sub": "", "detail": ""})
        )
        for row in rows:
            if str(row.get("statement_tab") or "").strip() != "قائمة الدخل":
                continue
            rule = classify_income_row(row)
            detail_title = str(row.get("detail_tab") or row.get("account_display") or row.get("account_name") or rule.subsection_label).strip() or rule.subsection_label
            opening_value, closing_value = self._amount_pair(row)
            bucket = buckets[rule.category][detail_title]
            bucket["opening"] += opening_value
            bucket["closing"] += closing_value
            bucket["main"] = str(row.get("main_tab") or "")
            bucket["sub"] = rule.subsection_label
            bucket["detail"] = detail_title
        return buckets
