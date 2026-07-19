from __future__ import annotations

from collections import defaultdict
from typing import Any

from ..classification import CATEGORY_METADATA


class IncomeStatementBuildMixin:
    def build(self, engagement_file, standard_model: dict[str, Any] | None, notes_payload: dict[str, Any]) -> dict[str, Any]:
        rows = (standard_model or {}).get("rows", []) if standard_model else []
        classified = self._collect_classified_lines(rows)
        tax_profile = getattr(engagement_file, "tax_profile", "zakat") or "zakat"
        profit_before_tax_label, tax_charge_label, net_result_label = self._tax_labels(tax_profile)

        statement_rows: list[dict[str, Any]] = []
        bucket_totals: dict[str, dict[str, float]] = defaultdict(lambda: {"opening": 0.0, "closing": 0.0})

        operating_rows: list[dict[str, Any]] = []
        self._append_subsection(operating_rows, "operating", "إيرادات تشغيلية", classified, bucket_totals)
        self._append_subsection(operating_rows, "operating", "تكلفة المبيعات", classified, bucket_totals)
        operating_revenue_opening = bucket_totals["operating:إيرادات تشغيلية"]["opening"]
        operating_revenue_closing = bucket_totals["operating:إيرادات تشغيلية"]["closing"]
        cost_opening = bucket_totals["operating:تكلفة المبيعات"]["opening"]
        cost_closing = bucket_totals["operating:تكلفة المبيعات"]["closing"]
        gross_profit_opening = operating_revenue_opening - cost_opening
        gross_profit_closing = operating_revenue_closing - cost_closing
        self._append_total(operating_rows, "مجمل الربح", gross_profit_opening, gross_profit_closing)
        self._append_subsection(operating_rows, "operating", "مصروفات إدارية وعمومية", classified, bucket_totals)
        self._append_subsection(operating_rows, "operating", "مصروفات تشغيلية", classified, bucket_totals)
        operating_exp_opening = bucket_totals["operating:مصروفات تشغيلية"]["opening"]
        operating_exp_closing = bucket_totals["operating:مصروفات تشغيلية"]["closing"]
        admin_opening = bucket_totals["operating:مصروفات إدارية وعمومية"]["opening"]
        admin_closing = bucket_totals["operating:مصروفات إدارية وعمومية"]["closing"]
        operating_profit_opening = gross_profit_opening - operating_exp_opening - admin_opening
        operating_profit_closing = gross_profit_closing - operating_exp_closing - admin_closing
        self._append_total(operating_rows, "الربح التشغيلي", operating_profit_opening, operating_profit_closing)
        if operating_rows:
            statement_rows.append({"type": "section", "label": CATEGORY_METADATA["operating"]["label"]})
            statement_rows.extend(operating_rows)

        investing_rows: list[dict[str, Any]] = []
        self._append_subsection(investing_rows, "investing", "إيرادات استثمارية", classified, bucket_totals)
        self._append_subsection(investing_rows, "investing", "مصروفات استثمارية", classified, bucket_totals)
        investing_income_opening = bucket_totals["investing:إيرادات استثمارية"]["opening"]
        investing_income_closing = bucket_totals["investing:إيرادات استثمارية"]["closing"]
        investing_exp_opening = bucket_totals["investing:مصروفات استثمارية"]["opening"]
        investing_exp_closing = bucket_totals["investing:مصروفات استثمارية"]["closing"]
        investing_result_opening = investing_income_opening - investing_exp_opening
        investing_result_closing = investing_income_closing - investing_exp_closing
        profit_before_financing_and_tax_opening = operating_profit_opening + investing_result_opening
        profit_before_financing_and_tax_closing = operating_profit_closing + investing_result_closing
        self._append_total(investing_rows, "صافي نتيجة الاستثمار", investing_result_opening, investing_result_closing)
        self._append_total(investing_rows, "الربح قبل التمويل والضرائب", profit_before_financing_and_tax_opening, profit_before_financing_and_tax_closing)
        if investing_rows:
            statement_rows.append({"type": "section", "label": CATEGORY_METADATA["investing"]["label"]})
            statement_rows.extend(investing_rows)

        financing_rows: list[dict[str, Any]] = []
        self._append_subsection(financing_rows, "financing", "إيرادات تمويلية", classified, bucket_totals)
        self._append_subsection(financing_rows, "financing", "مصروفات تمويلية", classified, bucket_totals)
        financing_income_opening = bucket_totals["financing:إيرادات تمويلية"]["opening"]
        financing_income_closing = bucket_totals["financing:إيرادات تمويلية"]["closing"]
        financing_exp_opening = bucket_totals["financing:مصروفات تمويلية"]["opening"]
        financing_exp_closing = bucket_totals["financing:مصروفات تمويلية"]["closing"]
        financing_result_opening = financing_income_opening - financing_exp_opening
        financing_result_closing = financing_income_closing - financing_exp_closing
        profit_before_tax_opening = profit_before_financing_and_tax_opening + financing_result_opening
        profit_before_tax_closing = profit_before_financing_and_tax_closing + financing_result_closing
        self._append_total(financing_rows, "صافي نتيجة التمويل", financing_result_opening, financing_result_closing)
        self._append_total(financing_rows, profit_before_tax_label, profit_before_tax_opening, profit_before_tax_closing)
        if financing_rows:
            statement_rows.append({"type": "section", "label": CATEGORY_METADATA["financing"]["label"]})
            statement_rows.extend(financing_rows)

        tax_charge_opening = bucket_totals["tax:مصروف الزكاة والضريبة"]["opening"]
        tax_charge_closing = bucket_totals["tax:مصروف الزكاة والضريبة"]["closing"]
        net_profit_from_continuing_opening = profit_before_tax_opening - tax_charge_opening
        net_profit_from_continuing_closing = profit_before_tax_closing - tax_charge_closing
        if abs(tax_charge_opening) > 1e-9 or abs(tax_charge_closing) > 1e-9:
            tax_rows: list[dict[str, Any]] = []
            self._append_subsection(tax_rows, "tax", "مصروف الزكاة والضريبة", classified, bucket_totals)
            self._append_total(tax_rows, "صافي الربح من العمليات المستمرة", net_profit_from_continuing_opening, net_profit_from_continuing_closing)
            if tax_rows:
                statement_rows.append({"type": "section", "label": CATEGORY_METADATA["tax"]["label"]})
                statement_rows.extend(tax_rows)

        discontinued_result_opening = bucket_totals["discontinued:نتائج العمليات المتوقفة"]["opening"]
        discontinued_result_closing = bucket_totals["discontinued:نتائج العمليات المتوقفة"]["closing"]
        net_profit_opening = net_profit_from_continuing_opening + discontinued_result_opening
        net_profit_closing = net_profit_from_continuing_closing + discontinued_result_closing
        if abs(discontinued_result_opening) > 1e-9 or abs(discontinued_result_closing) > 1e-9:
            discontinued_rows: list[dict[str, Any]] = []
            self._append_subsection(discontinued_rows, "discontinued", "نتائج العمليات المتوقفة", classified, bucket_totals)
            if discontinued_rows:
                statement_rows.append({"type": "section", "label": CATEGORY_METADATA["discontinued"]["label"]})
                statement_rows.extend(discontinued_rows)
        self._append_total(statement_rows, net_result_label, net_profit_opening, net_profit_closing)

        notes = [
            "تعرض القائمة وفق هيكل IFRS 18 إلى خمس فئات: تشغيل، استثمار، تمويل، ضرائب الدخل، والعمليات المتوقفة.",
            "يوضع مجمل الربح مباشرة بعد إجمالي تكلفة المبيعات لأنه ناتج تشغيلي مباشر قبل مصروفات التشغيل والإدارة.",
            "الفوائد المدفوعة تُصنف ضمن التمويل، والفوائد المكتسبة وعوائد الاستثمارات ضمن الاستثمار متى أمكن تمييزها من التبويب.",
            "نقطة البداية الزكوية تبقى صافي الربح النهائي أو الربح قبل الزكاة/الضريبة ثم تُطبق التعديلات داخل تبويب الربح المعدل.",
        ]

        return {
            "available": bool(standard_model and standard_model.get("available")),
            "statement_name": "قائمة الربح أو الخسارة وفق IFRS 18",
            "rows": statement_rows,
            "summary": {
                "revenues": self.format_amount(operating_revenue_closing),
                "cost_of_revenue": self.format_amount(cost_closing),
                "gross_profit": self.format_signed_amount(gross_profit_closing),
                "operating_profit": self.format_signed_amount(operating_profit_closing),
                "profit_before_financing_and_tax": self.format_signed_amount(profit_before_financing_and_tax_closing),
                "profit_before_tax": self.format_signed_amount(profit_before_tax_closing),
                "tax_charge": self.format_amount(tax_charge_closing),
                "net_profit": self.format_signed_amount(net_profit_closing),
                "revenues_value": operating_revenue_closing,
                "cost_of_revenue_value": cost_closing,
                "gross_profit_value": gross_profit_closing,
                "operating_profit_value": operating_profit_closing,
                "profit_before_financing_and_tax_value": profit_before_financing_and_tax_closing,
                "profit_before_tax_value": profit_before_tax_closing,
                "tax_charge_value": tax_charge_closing,
                "net_profit_value": net_profit_closing,
                "discontinued_result_value": discontinued_result_closing,
                "profit_before_financing_and_tax_label": "الربح قبل التمويل والضرائب",
                "profit_before_tax_label": profit_before_tax_label,
                "tax_charge_label": tax_charge_label,
                "net_result_label": net_result_label,
            },
            "notes": notes,
        }
