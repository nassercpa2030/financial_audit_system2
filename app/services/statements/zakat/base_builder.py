from __future__ import annotations

from datetime import date, timedelta
from typing import Any

from dateutil.relativedelta import relativedelta

from ..base import StatementFormattingMixin


class ZakatBaseBuilder(StatementFormattingMixin):
    EQUITY_OPENING_KEYWORDS = {
        "capital": ("رأس المال",),
        "retained": ("أرباح مبقاة", "أرباح مرحلة", "نتائج سابقة"),
        "reserves": ("احتياطي",),
        "share_premium": ("علاوة الإصدار",),
        "treasury_shares": ("أسهم خزينة",),
        "fair_value": ("قيمة عادلة", "القيمة العادلة", "إعادة تقييم"),
    }

    def _row_amounts(self, row: dict[str, Any]) -> tuple[float, float]:
        opening_side = str(row.get("opening_side") or "").strip()
        closing_side = str(row.get("closing_side") or "").strip()
        opening_balance = self.to_float(row.get("opening_balance"))
        closing_balance = self.to_float(row.get("closing_balance"))
        if not opening_side and abs(opening_balance) < 1e-9:
            opening_value = self.to_float(row.get("opening_debit")) - self.to_float(row.get("opening_credit"))
        else:
            opening_value = opening_balance if opening_side == "مدين" else -opening_balance if opening_side == "دائن" else opening_balance
        if not closing_side and abs(closing_balance) < 1e-9:
            closing_value = self.to_float(row.get("closing_debit")) - self.to_float(row.get("closing_credit"))
        else:
            closing_value = closing_balance if closing_side == "مدين" else -closing_balance if closing_side == "دائن" else closing_balance
        return opening_value, closing_value

    def _default_period_start(self, period_end: date) -> date:
        return (period_end - relativedelta(years=1)) + timedelta(days=1)

    def _period_metrics(self, engagement_file) -> tuple[str, str, str, int, float]:
        period_end = getattr(engagement_file, "period_end", None)
        if not isinstance(period_end, date):
            return "normal", "", "", 0, 0.0

        period_mode = str(getattr(engagement_file, "zakat_period_mode", "normal") or "normal").strip() or "normal"
        start_override = getattr(engagement_file, "zakat_period_start_override", None)
        period_start = start_override if isinstance(start_override, date) and period_mode in {"extended", "short"} else self._default_period_start(period_end)
        day_count = (period_end - period_start).days + 1 if period_start <= period_end else 0
        rate_percent = 2.5 * (day_count / 354.0) if day_count > 0 else 0.0
        return period_mode, period_start.isoformat(), period_end.isoformat(), day_count, rate_percent

    def build(self, engagement_file, standard_model: dict[str, Any] | None, adjusted_profit: dict[str, Any], equity_statement: dict[str, Any]) -> dict[str, Any]:
        rows = (standard_model or {}).get("rows", []) if standard_model else []

        opening_capital = opening_retained = opening_reserves = opening_share_premium = 0.0
        treasury_shares = fair_value_reserve = long_term_liabilities = non_current_assets = 0.0

        for row in rows:
            if str(row.get("statement_tab") or "").strip() != "المركز المالي":
                continue
            main = str(row.get("main_tab") or "").strip()
            sub = str(row.get("sub_tab") or "").strip()
            detail = str(row.get("detail_tab") or "").strip()
            pool = " | ".join([sub, detail, str(row.get("account_name") or ""), str(row.get("account_display") or "")]).lower()
            opening_value, closing_value = self._row_amounts(row)
            if main == "حقوق الملكية":
                if any(token.lower() in pool for token in self.EQUITY_OPENING_KEYWORDS["capital"]):
                    opening_capital += abs(opening_value)
                elif any(token.lower() in pool for token in self.EQUITY_OPENING_KEYWORDS["retained"]):
                    opening_retained += abs(opening_value)
                elif any(token.lower() in pool for token in self.EQUITY_OPENING_KEYWORDS["fair_value"]):
                    fair_value_reserve += abs(closing_value)
                elif any(token.lower() in pool for token in self.EQUITY_OPENING_KEYWORDS["treasury_shares"]):
                    treasury_shares += abs(closing_value)
                elif any(token.lower() in pool for token in self.EQUITY_OPENING_KEYWORDS["reserves"]):
                    opening_reserves += abs(opening_value)
                elif any(token.lower() in pool for token in self.EQUITY_OPENING_KEYWORDS["share_premium"]):
                    opening_share_premium += abs(opening_value)
            elif main in {"الخصوم", "المطلوبات"} and sub == "غير متداولة":
                long_term_liabilities += abs(opening_value)
            elif main in {"الأصول", "الموجودات"} and sub == "غير متداولة":
                non_current_assets += closing_value

        adjusted_profit_value = self.to_float(adjusted_profit.get("adjusted_profit_value"))
        additions = [
            {"label": "رأس المال أول المدة", "amount_value": opening_capital, "amount": self.format_amount(opening_capital)},
            {"label": "الأرباح المبقاة أول المدة", "amount_value": opening_retained, "amount": self.format_amount(opening_retained)},
            {"label": "الاحتياطيات أول المدة", "amount_value": opening_reserves, "amount": self.format_amount(opening_reserves)},
            {"label": "علاوة الإصدار", "amount_value": opening_share_premium, "amount": self.format_amount(opening_share_premium)},
            {"label": "الديون طويلة الأجل", "amount_value": long_term_liabilities, "amount": self.format_amount(long_term_liabilities)},
            {"label": "صافي الربح المعدل للسنة", "amount_value": max(adjusted_profit_value, 0.0), "amount": self.format_signed_amount(max(adjusted_profit_value, 0.0))},
        ]
        deductions = [
            {"label": "صافي الأصول غير المتداولة", "amount_value": max(non_current_assets, 0.0), "amount": self.format_amount(max(non_current_assets, 0.0))},
            {"label": "أسهم الخزينة", "amount_value": treasury_shares, "amount": self.format_amount(treasury_shares)},
            {"label": "احتياطي القيمة العادلة المستبعد", "amount_value": fair_value_reserve, "amount": self.format_amount(fair_value_reserve)},
        ]

        additions_total = sum(self.to_float(item.get("amount_value")) for item in additions)
        deductions_total = sum(self.to_float(item.get("amount_value")) for item in deductions)
        zakat_base_before_minimum = additions_total - deductions_total
        zakat_base_final = max(zakat_base_before_minimum, adjusted_profit_value)
        if adjusted_profit_value <= 0 and zakat_base_before_minimum <= 0:
            zakat_base_final = 0.0

        period_mode, period_start, period_end, day_count, rate_percent = self._period_metrics(engagement_file)
        effective_rate_ratio = 0.025 * (day_count / 354.0) if day_count > 0 else 0.0
        zakat_due = zakat_base_final * effective_rate_ratio
        zakat_due_recognized_in_bs = max(zakat_due, 0.0)

        visible_additions = [item for item in additions if abs(self.to_float(item.get("amount_value"))) > 1e-9]
        visible_deductions = [item for item in deductions if abs(self.to_float(item.get("amount_value"))) > 1e-9]

        return {
            "available": bool(standard_model and standard_model.get("available")),
            "period_mode": period_mode,
            "period_start": period_start,
            "period_end": period_end,
            "day_count": day_count,
            "zakat_rate": f"{rate_percent:.3f}%" if rate_percent else "",
            "zakat_rate_value": rate_percent,
            "additions": visible_additions,
            "deductions": visible_deductions,
            "non_current_assets_source": "closing_financial_position",
            "additions_total": self.format_amount(additions_total),
            "additions_total_value": additions_total,
            "deductions_total": self.format_amount(deductions_total),
            "deductions_total_value": deductions_total,
            "zakat_base_before_minimum": self.format_signed_amount(zakat_base_before_minimum),
            "zakat_base_before_minimum_value": zakat_base_before_minimum,
            "zakat_base_final": self.format_signed_amount(zakat_base_final),
            "zakat_base_final_value": zakat_base_final,
            "zakat_due": self.format_signed_amount(zakat_due),
            "zakat_due_value": zakat_due,
            "zakat_due_recognized_in_bs": self.format_amount(zakat_due_recognized_in_bs),
            "zakat_due_recognized_in_bs_value": zakat_due_recognized_in_bs,
            "notes": [
                "الإضافات للوعاء تؤخذ أساسًا من حقوق الملكية والالتزامات طويلة الأجل، والحسومات من الأصول غير المتداولة.",
                "صافي الأصول غير المتداولة في هذا الإيضاح يعتمد على الصافي النهائي للحسابات غير المتداولة بعد خصم الحسابات المقابلة مثل مجمع الإهلاك، وليس على جمع القيم المطلقة.",
                "احتياطي القيمة العادلة وأسهم الخزينة المستبعدان من الوعاء يعتمدان على الرصيد الختامي القائم في حقوق الملكية وليس على رصيد أول المدة.",
                "في الوضع العادي تُحسب بداية الفترة الزكوية تلقائيًا، ويمكن للمراجع تحديد بداية مختلفة عند السنة المطولة أو القصيرة على مستوى الملف كله.",
                "الزكاة المحتسبة تعتمد على 2.5% للسنة الهجرية الكاملة مع معامل تناسب بعدد الأيام الفعلية للفترة ÷ 354 يومًا.",
                "الزكاة المعترف بها في المركز المالي تُقص عند الصفر، فلا يظهر التزام زكوي سالب أو صفري أقل من الصفر.",
            ],
        }
