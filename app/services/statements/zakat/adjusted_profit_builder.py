from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from ..base import StatementFormattingMixin


@dataclass(frozen=True)
class AdjustmentRule:
    code: str
    label: str
    kind: str  # addition | deduction
    keywords: tuple[str, ...]


RULES: tuple[AdjustmentRule, ...] = (
    AdjustmentRule("provisions_created", "المخصصات المكونة خلال العام", "addition", ()),
    AdjustmentRule("non_licensed_donations", "التبرعات لجهات غير مرخصة", "addition", ("تبرع", "تبرعات")),
    AdjustmentRule("partner_benefits", "الرواتب والمزايا للشركاء", "addition", ("شريك", "شركاء", "مسحوبات شخصية")),
    AdjustmentRule("unsupported_expenses", "المصاريف غير المؤيدة بمستندات", "addition", ("غير مؤيدة", "بدون مستند", "مستندات")),
    AdjustmentRule("excess_depreciation", "الاستهلاك الزائد", "addition", ("استهلاك زائد",)),
    AdjustmentRule("personal_and_capital", "المصاريف الشخصية والرأسمالية", "addition", ("شخصية", "رأسمالية", "رسملة", "رسمل")),
    AdjustmentRule("provisions_used", "المخصصات المستخدمة خلال العام", "deduction", ("استخدام مخصص", "مخصص مستخدم", "المخصصات المستخدمة")),
    AdjustmentRule("zakated_investment_income", "أرباح الاستثمارات المحسومة", "deduction", ("توزيعات أرباح", "أرباح استثمارات", "شركة سعودية")),
    AdjustmentRule("capital_gains_fixed_assets", "الأرباح الرأسمالية للأصول", "deduction", ("ربح بيع أصل", "ربح بيع أصول", "أرباح رأسمالية")),
    AdjustmentRule("written_off_bad_debts", "الديون المعدومة المشطوبة", "deduction", ("دين معدوم", "ديون معدومة", "شطب دين")),
)


class AdjustedProfitBuilder(StatementFormattingMixin):
    PROVISION_KEYWORDS = ("مخصص", "هبوط", "ترك الخدمة", "الديون المشكوك")

    def _amount_pair(self, row: dict[str, Any]) -> tuple[float, float]:
        opening = abs(self.to_float(row.get("opening_balance")))
        if abs(opening) < 1e-9:
            opening = abs(self.to_float(row.get("opening_debit")) - self.to_float(row.get("opening_credit")))
        closing = abs(self.to_float(row.get("closing_balance")))
        if abs(closing) < 1e-9:
            closing = abs(self.to_float(row.get("closing_debit")) - self.to_float(row.get("closing_credit")))
        return opening, closing

    def _credit_balance(self, row: dict[str, Any], phase: str) -> float:
        side = str(row.get(f"{phase}_side") or "").strip()
        balance = self.to_float(row.get(f"{phase}_balance"))
        if side == "دائن":
            return abs(balance)
        if side == "مدين":
            return 0.0
        credit = self.to_float(row.get(f"{phase}_credit"))
        debit = self.to_float(row.get(f"{phase}_debit"))
        return max(credit - debit, 0.0)

    def _provisions_created_amount(self, rows: list[dict[str, Any]]) -> float:
        opening_total = 0.0
        closing_total = 0.0
        for row in rows:
            if str(row.get("statement_tab") or "").strip() != "المركز المالي":
                continue
            pool = " | ".join(str(row.get(key) or "").lower() for key in ("sub_tab", "detail_tab", "account_name", "account_display"))
            if not any(keyword.lower() in pool for keyword in self.PROVISION_KEYWORDS):
                continue
            opening_total += self._credit_balance(row, "opening")
            closing_total += self._credit_balance(row, "closing")
        return max(closing_total - opening_total, 0.0)

    def build(self, standard_model: dict[str, Any] | None, income_statement: dict[str, Any]) -> dict[str, Any]:
        rows = (standard_model or {}).get("rows", []) if standard_model else []
        income_rows = [row for row in rows if str(row.get("statement_tab") or "").strip() == "قائمة الدخل"]
        additions: list[dict[str, Any]] = []
        deductions: list[dict[str, Any]] = []
        consumed_rows: set[int] = set()

        for rule in RULES:
            if rule.code == "provisions_created":
                amount_value = self._provisions_created_amount(rows)
            else:
                amount_value = 0.0
                for idx, row in enumerate(income_rows):
                    if idx in consumed_rows:
                        continue
                    pool = " | ".join(str(row.get(key) or "").lower() for key in ("detail_tab", "sub_tab", "account_name", "account_display"))
                    if not any(keyword.lower() in pool for keyword in rule.keywords):
                        continue
                    _opening, closing = self._amount_pair(row)
                    amount_value += closing
                    consumed_rows.add(idx)
            payload = {
                "code": rule.code,
                "label": rule.label,
                "amount_value": amount_value,
                "amount": self.format_amount(amount_value) if rule.kind == "addition" else self.format_signed_amount(amount_value),
            }
            if rule.kind == "addition":
                additions.append(payload)
            else:
                deductions.append(payload)

        additions_total = sum(self.to_float(item.get("amount_value")) for item in additions)
        deductions_total = sum(self.to_float(item.get("amount_value")) for item in deductions)
        accounting_net_profit = self.to_float(income_statement.get("summary", {}).get("net_profit_value"))
        adjusted_profit = accounting_net_profit + additions_total - deductions_total

        visible_additions = [item for item in additions if abs(self.to_float(item.get("amount_value"))) > 1e-9]
        visible_deductions = [item for item in deductions if abs(self.to_float(item.get("amount_value"))) > 1e-9]

        return {
            "available": bool(income_statement.get("available")),
            "title": "تبويب الربح المعدل زكويًا",
            "accounting_net_profit": self.format_signed_amount(accounting_net_profit),
            "accounting_net_profit_value": accounting_net_profit,
            "additions": visible_additions,
            "deductions": visible_deductions,
            "additions_total": self.format_amount(additions_total),
            "additions_total_value": additions_total,
            "deductions_total": self.format_amount(deductions_total),
            "deductions_total_value": deductions_total,
            "adjusted_profit": self.format_signed_amount(adjusted_profit),
            "adjusted_profit_value": adjusted_profit,
            "minimum_base_hint": self.format_signed_amount(max(adjusted_profit, 0.0)),
            "loss_carryforward_note": "إذا نتجت خسارة معدلة فلا تستحق زكاة على الربح، وتُرحل الخسارة وفق الضوابط النظامية." if adjusted_profit <= 0 else "",
            "notes": [
                "هذا التبويب يفصل بين الربح المحاسبي والربح المعدل زكويًا عبر الإضافات والحسومات المعتمدة.",
                "المخصصات المكونة خلال العام تحتسب من فرق رصيد المخصص الدائن بين أول المدة وآخرها، ويظهر فقط الجزء الموجب منها.",
                "أي صف قيمته النهائية صفر لا يظهر في العرض الافتراضي لتقليل الضوضاء في الإيضاح.",
            ],
        }
