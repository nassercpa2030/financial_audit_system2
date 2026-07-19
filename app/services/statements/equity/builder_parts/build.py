from __future__ import annotations

from collections import defaultdict

from ...base import StatementFormattingMixin
from .row_formatting import EquityRowFormattingMixin
from .source_collection import EquitySourceCollectionMixin


class EquityBuildMixin(StatementFormattingMixin, EquitySourceCollectionMixin, EquityRowFormattingMixin):
    def build(self, standard_model: dict | None, balance_sheet: dict, income_statement: dict) -> dict:
        rows = (standard_model or {}).get("rows", []) if standard_model else []
        opening = self._collect_opening(rows)
        closing = self._collect_closing_from_balance_sheet(balance_sheet)

        net_profit = self.to_float(income_statement.get("summary", {}).get("net_profit_value"))
        oci_movement = closing.get("fair_value_reserve", 0.0) - opening.get("fair_value_reserve", 0.0)
        residual = defaultdict(float)
        for key, _title in self.COLUMN_ORDER:
            residual[key] = closing.get(key, 0.0) - opening.get(key, 0.0)
        residual["retained_earnings"] -= net_profit
        residual["fair_value_reserve"] -= oci_movement

        capital_row_values = defaultdict(float)
        for key in ("capital", "share_premium"):
            capital_row_values[key] = residual.get(key, 0.0)
            residual[key] -= capital_row_values[key]

        reserve_row_values = defaultdict(float)
        for key in ("statutory_reserve", "other_reserves"):
            reserve_row_values[key] = residual.get(key, 0.0)
            residual[key] -= reserve_row_values[key]
        reserve_row_values["retained_earnings"] = residual.get("retained_earnings", 0.0)
        residual["retained_earnings"] -= reserve_row_values["retained_earnings"]

        treasury_row_values = defaultdict(float)
        treasury_row_values["treasury_shares"] = residual.get("treasury_shares", 0.0)
        residual["treasury_shares"] -= treasury_row_values["treasury_shares"]

        rows_payload = []
        for label, values, row_code in [
            ("رصيد بداية العام", opening, "opening-balance"),
            ("أثر التغير في السياسات المحاسبية", defaultdict(float), "accounting-policy-change"),
            ("الرصيد المعدل لبداية العام", opening, "adjusted-opening-balance"),
            ("صافي ربح / (خسارة) السنة", defaultdict(float, {"retained_earnings": net_profit}), "net-profit-for-year"),
            ("الدخل الشامل الآخر / احتياطي القيمة العادلة", defaultdict(float, {"fair_value_reserve": oci_movement}), "other-comprehensive-income"),
            ("زيادة / (تخفيض) رأس المال وعلاوة الإصدار", capital_row_values, "capital-movements"),
            ("التحويل للاحتياطيات / التوزيعات", reserve_row_values, "reserve-transfers-and-distributions"),
            ("أسهم الخزينة", treasury_row_values, "treasury-shares"),
            ("حركات مباشرة أخرى على حقوق الملكية", residual, "other-direct-equity-movements"),
            ("رصيد نهاية العام", closing, "closing-balance"),
        ]:
            row = self._movement_row(label, values, row_code)
            if row is not None:
                rows_payload.append(row)

        closing_total = sum(closing.get(key, 0.0) for key, _title in self.COLUMN_ORDER)
        balance_sheet_equity = self.to_float(balance_sheet.get("summary", {}).get("equity_total_value"))
        bridge_difference = closing_total - balance_sheet_equity

        return {
            "available": bool(standard_model and standard_model.get("available")),
            "statement_name": "قائمة التغيرات في حقوق الملكية",
            "columns": [title for _key, title in self.COLUMN_ORDER] + ["الإجمالي"],
            "rows": rows_payload,
            "summary": {
                "closing_total": self.format_signed_amount(closing_total),
                "balance_sheet_equity": self.format_signed_amount(balance_sheet_equity),
                "bridge_difference": self.format_signed_amount(bridge_difference),
                "bridge_status": "متطابق" if abs(bridge_difference) < 1e-9 else "يحتاج مراجعة",
            },
            "notes": [
                "ترحل نتيجة السنة من قائمة الدخل إلى الأرباح المبقاة داخل هذه القائمة بوصفها الجسر بين الربح والمركز المالي.",
                "يظهر الدخل الشامل الآخر في عمود مستقل مثل احتياطي القيمة العادلة ويستبعد زكويًا حتى يتحقق.",
                "أي صف قيمته النهائية صفر يُخفى من العرض الافتراضي لتبقى الحركات المؤثرة فقط ظاهرة للمراجع.",
                "يجب أن يطابق رصيد نهاية العام هنا إجمالي حقوق الملكية في قائمة المركز المالي لنفس الفترة.",
            ],
        }
