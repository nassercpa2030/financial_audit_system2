from __future__ import annotations

from typing import Any

from ..base import StatementFormattingMixin


class ProfitTabBuilder(StatementFormattingMixin):
    def build(self, income_statement: dict[str, Any]) -> dict[str, Any]:
        summary = income_statement.get("summary", {})
        raw_lines = [
            {"label": "الإيرادات التشغيلية", "amount": summary.get("revenues") or ""},
            {"label": "تكلفة المبيعات", "amount": summary.get("cost_of_revenue") or ""},
            {"label": "مجمل الربح", "amount": summary.get("gross_profit") or "", "emphasis": "main"},
            {"label": "الربح التشغيلي", "amount": summary.get("operating_profit") or "", "emphasis": "main"},
            {"label": summary.get("profit_before_financing_and_tax_label") or "الربح قبل التمويل والضرائب", "amount": summary.get("profit_before_financing_and_tax") or "", "emphasis": "main"},
            {"label": summary.get("profit_before_tax_label") or "الربح قبل الزكاة/الضريبة", "amount": summary.get("profit_before_tax") or "", "emphasis": "main"},
            {"label": summary.get("tax_charge_label") or "الزكاة/الضريبة", "amount": summary.get("tax_charge") or ""},
            {"label": summary.get("net_result_label") or "صافي الربح", "amount": summary.get("net_profit") or "", "emphasis": "main"},
        ]
        lines = [line for line in raw_lines if str(line.get("amount") or "").strip()]
        return {
            "available": bool(income_statement.get("available")),
            "title": "تبويب الربح",
            "lines": lines,
            "notes": [
                "هذا التبويب يعرض الربح المحاسبي الرسمي كما خرج من قائمة الدخل قبل أي تعديلات زكوية.",
                "الأرقام هنا هي نقطة الانطلاق لتبويب الربح المعدل ومحرك الزكاة.",
            ],
        }


class MPMDisclosureBuilder(StatementFormattingMixin):
    KEYWORDS_DEPRECIATION = ("استهلاك", "إطفاء")
    KEYWORDS_NON_RECURRING_GAIN = ("بيع أصل", "بيع أصول", "ربح بيع")
    KEYWORDS_IMPAIRMENT = ("انخفاض قيمة", "هبوط")

    def _amount_pair(self, row: dict[str, Any]) -> tuple[float, float]:
        opening = abs(self.to_float(row.get("opening_balance")))
        if abs(opening) < 1e-9:
            opening = abs(self.to_float(row.get("opening_debit")) - self.to_float(row.get("opening_credit")))
        closing = abs(self.to_float(row.get("closing_balance")))
        if abs(closing) < 1e-9:
            closing = abs(self.to_float(row.get("closing_debit")) - self.to_float(row.get("closing_credit")))
        return opening, closing

    def build(self, standard_model: dict[str, Any] | None, income_statement: dict[str, Any]) -> dict[str, Any]:
        rows = (standard_model or {}).get("rows", []) if standard_model else []
        depreciation = 0.0
        non_recurring_gains = 0.0
        impairments = 0.0
        for row in rows:
            if str(row.get("statement_tab") or "").strip() != "قائمة الدخل":
                continue
            pool = " | ".join(str(row.get(key) or "").lower() for key in ("detail_tab", "account_name", "account_display"))
            _opening, closing = self._amount_pair(row)
            if any(token in pool for token in self.KEYWORDS_DEPRECIATION):
                depreciation += closing
            if any(token in pool for token in self.KEYWORDS_NON_RECURRING_GAIN):
                non_recurring_gains += closing
            if any(token in pool for token in self.KEYWORDS_IMPAIRMENT):
                impairments += closing

        operating_profit_value = self.to_float(income_statement.get("summary", {}).get("operating_profit_value"))
        adjusted_ebitda = operating_profit_value + depreciation - non_recurring_gains + impairments
        metric_available = abs(adjusted_ebitda) > 1e-9 or abs(depreciation) > 1e-9 or abs(non_recurring_gains) > 1e-9 or abs(impairments) > 1e-9
        rows_payload = []
        if metric_available:
            rows_payload = [
                {"label": "الربح التشغيلي (وفق القائمة الرسمية)", "amount": self.format_signed_amount(operating_profit_value)},
                {"label": "(+) الاستهلاك والإطفاء", "amount": self.format_amount(depreciation)},
                {"label": "(-) أرباح بيع أصول غير متكررة", "amount": self.format_amount(non_recurring_gains)},
                {"label": "(+) خسائر/هبوط قيمة غير متكررة", "amount": self.format_amount(impairments)},
                {"label": "مقياس أداء الإدارة: EBITDA المعدل", "amount": self.format_signed_amount(adjusted_ebitda), "emphasis": "main"},
            ]
        return {
            "available": metric_available,
            "title": "إفصاح مقاييس أداء الإدارة (MPMs)",
            "definition": "يستخدم هذا الإفصاح لشرح المقاييس غير القياسية التي تعتمدها الإدارة مع مطابقتها بأقرب رقم رسمي داخل قائمة الدخل.",
            "rows": rows_payload,
            "notes": [
                "أي تعديل يظهر هنا يجب أن يكون ثابت التطبيق بين السنوات أو يُفصح عن سبب تغييره.",
                "الأثر الزكوي والضريبي لهذه التعديلات يُراجع بالتوازي مع تبويب الربح المعدل.",
            ],
        }
