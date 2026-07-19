from __future__ import annotations

from collections import defaultdict
from typing import Any

from .base import StatementFormattingMixin


class CashFlowBuilder(StatementFormattingMixin):
    """
    قائمة التدفقات النقدية – الطريقة غير المباشرة
    ===================================================
    المصادر:
      - standard_model.rows  → تبويب رباعي كامل لكل حساب
      - notes_payload        → إيضاحات المركز المالي (تغيرات رأس المال العامل)
      - income_statement     → ملخص قائمة الدخل (نقطة البداية + الزكاة + التمويل)

    هيكل القائمة:
      1. الأنشطة التشغيلية   (غير مباشرة – تبدأ بالربح وتُضيف/تطرح)
      2. الأنشطة الاستثمارية (مباشرة من تغيرات الأصول غير المتداولة)
      3. الأنشطة التمويلية   (مباشرة من تغيرات الخصوم غير المتداولة + حقوق الملكية)
      4. ملخص: صافي التغير + رصيد النقد أول المدة + رصيد النقد آخر المدة
    """

    DEPRECIATION_DETAIL_TABS = {"استهلاك", "مجمع إهلاك", "إطفاء", "استهلاك وإطفاء"}
    DEPRECIATION_KEYWORDS = ("استهلاك", "إطفاء", "اهلاك", "depreciation", "amortization")

    NON_CURRENT_ASSET_INVESTING_TABS = {
        "استثمارات",
        "مشروعات تحت التنفيذ",
        "أصول غير ملموسة",
        "أصول غير متداولة أخرى",
    }

    LONG_TERM_LIABILITY_TABS = {
        "قرض طويل الأجل",
        "قروض طويلة الأجل",
        "التزامات غير متداولة أخرى",
        "التزامات عقود إيجار",
    }

    PROVISION_LT_TABS = {
        "مكافأة نهاية الخدمة",
        "مخصصات",
        "مخصص مكافأة نهاية الخدمة",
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

    def _collect_depreciation(self, rows: list[dict[str, Any]]) -> float:
        total = 0.0
        for row in rows:
            if str(row.get("statement_tab") or "").strip() != "قائمة الدخل":
                continue
            detail = str(row.get("detail_tab") or "").strip()
            pool = " | ".join(str(row.get(k) or "").lower() for k in ("detail_tab", "account_name", "account_display"))
            if detail in self.DEPRECIATION_DETAIL_TABS or any(kw in pool for kw in self.DEPRECIATION_KEYWORDS):
                _opening, closing = self._row_amounts(row)
                total += abs(closing)
        return total

    def _working_capital_changes(self, note_map: dict[str, dict[str, Any]], rows: list[dict[str, Any]]) -> dict[str, float]:
        def note_change(key: str) -> float:
            note = note_map.get(key) or {}
            return self.to_float(note.get("closing_total_value")) - self.to_float(note.get("opening_total_value"))

        inventory_opening = 0.0
        inventory_closing = 0.0
        for row in rows:
            if str(row.get("statement_tab") or "").strip() != "المركز المالي":
                continue
            if str(row.get("main_tab") or "").strip() not in {"الأصول", "الموجودات"}:
                continue
            if str(row.get("detail_tab") or "").strip() != "مخزون":
                continue
            opening_v, closing_v = self._row_amounts(row)
            inventory_opening += opening_v
            inventory_closing += closing_v
        inventory_change = inventory_closing - inventory_opening

        return {
            "receivables": note_change("trade-receivables") + note_change("other-receivables"),
            "inventory": inventory_change,
            "payables": note_change("trade-payables") + note_change("other-payables"),
            "zakat": note_change("zakat-provision"),
        }

    def _long_term_provisions_movement(self, rows: list[dict[str, Any]]) -> float:
        totals: dict[str, float] = defaultdict(float)
        for row in rows:
            if str(row.get("statement_tab") or "").strip() != "المركز المالي":
                continue
            if str(row.get("main_tab") or "").strip() not in {"الخصوم", "المطلوبات"}:
                continue
            if str(row.get("sub_tab") or "").strip() != "غير متداولة":
                continue
            detail = str(row.get("detail_tab") or "").strip()
            if detail not in self.PROVISION_LT_TABS:
                continue
            opening_v, closing_v = self._row_amounts(row)
            totals["opening"] += abs(opening_v)
            totals["closing"] += abs(closing_v)
        return totals["closing"] - totals["opening"]

    def _investing_section(self, rows: list[dict[str, Any]], note_map: dict[str, dict[str, Any]]) -> tuple[list[dict[str, Any]], float]:
        lines: list[dict[str, Any]] = []
        total = 0.0

        ppe_note = note_map.get("property-plant-equipment") or {}
        ppe_change = self.to_float(ppe_note.get("closing_total_value")) - self.to_float(ppe_note.get("opening_total_value"))
        ppe_flow = -ppe_change
        if abs(ppe_flow) > 1e-9:
            lines.append({"label": "صافي التغير في الأصول الثابتة", "amount": self.format_signed_amount(ppe_flow), "amount_value": ppe_flow})
            total += ppe_flow

        investing_buckets: dict[str, dict[str, float]] = defaultdict(lambda: {"opening": 0.0, "closing": 0.0})
        for row in rows:
            if str(row.get("statement_tab") or "").strip() != "المركز المالي":
                continue
            if str(row.get("main_tab") or "").strip() not in {"الأصول", "الموجودات"}:
                continue
            if str(row.get("sub_tab") or "").strip() != "غير متداولة":
                continue
            detail = str(row.get("detail_tab") or "").strip()
            if detail not in self.NON_CURRENT_ASSET_INVESTING_TABS:
                continue
            opening_v, closing_v = self._row_amounts(row)
            investing_buckets[detail]["opening"] += opening_v
            investing_buckets[detail]["closing"] += closing_v

        investing_labels = {
            "استثمارات": "صافي التغير في الاستثمارات",
            "مشروعات تحت التنفيذ": "صافي التغير في مشروعات تحت التنفيذ",
            "أصول غير ملموسة": "صافي التغير في الأصول غير الملموسة",
            "أصول غير متداولة أخرى": "صافي التغير في الأصول غير المتداولة الأخرى",
        }
        for detail_tab, buckets in investing_buckets.items():
            change = buckets["closing"] - buckets["opening"]
            flow = -change
            if abs(flow) < 1e-9:
                continue
            lines.append({
                "label": investing_labels.get(detail_tab, f"صافي التغير في {detail_tab}"),
                "amount": self.format_signed_amount(flow),
                "amount_value": flow,
            })
            total += flow

        investing_income = 0.0
        for row in rows:
            if str(row.get("statement_tab") or "").strip() != "قائمة الدخل":
                continue
            if str(row.get("main_tab") or "").strip() != "الإيرادات":
                continue
            sub = str(row.get("sub_tab") or "").strip()
            if sub in {"إيرادات أخرى", "إيرادات استثمارية"}:
                _opening, closing = self._row_amounts(row)
                investing_income += abs(closing)
        if abs(investing_income) > 1e-9:
            lines.append({"label": "فوائد وعوائد استثمارية مقبوضة", "amount": self.format_amount(investing_income), "amount_value": investing_income})
            total += investing_income

        return lines, total

    def _financing_section(self, rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], float]:
        lines: list[dict[str, Any]] = []
        total = 0.0

        lt_buckets: dict[str, dict[str, float]] = defaultdict(lambda: {"opening": 0.0, "closing": 0.0})
        for row in rows:
            if str(row.get("statement_tab") or "").strip() != "المركز المالي":
                continue
            if str(row.get("main_tab") or "").strip() not in {"الخصوم", "المطلوبات"}:
                continue
            if str(row.get("sub_tab") or "").strip() != "غير متداولة":
                continue
            detail = str(row.get("detail_tab") or "").strip()
            if detail not in self.LONG_TERM_LIABILITY_TABS:
                continue
            opening_v, closing_v = self._row_amounts(row)
            lt_buckets[detail]["opening"] += abs(opening_v)
            lt_buckets[detail]["closing"] += abs(closing_v)

        for detail_tab, buckets in lt_buckets.items():
            change = buckets["closing"] - buckets["opening"]
            if abs(change) < 1e-9:
                continue
            lines.append({"label": f"صافي التغير في {detail_tab}", "amount": self.format_signed_amount(change), "amount_value": change})
            total += change

        equity_buckets: dict[str, dict[str, float]] = defaultdict(lambda: {"opening": 0.0, "closing": 0.0})
        capital_keywords = ("رأس المال", "علاوة الإصدار", "أسهم خزينة")
        for row in rows:
            if str(row.get("statement_tab") or "").strip() != "المركز المالي":
                continue
            if str(row.get("main_tab") or "").strip() != "حقوق الملكية":
                continue
            sub = str(row.get("sub_tab") or "").strip()
            pool = " | ".join(str(row.get(k) or "") for k in ("sub_tab", "detail_tab", "account_name", "account_display"))
            if not any(kw in pool for kw in capital_keywords):
                continue
            opening_v, closing_v = self._row_amounts(row)
            equity_buckets[sub]["opening"] += opening_v
            equity_buckets[sub]["closing"] += closing_v

        equity_change = sum(b["closing"] - b["opening"] for b in equity_buckets.values())
        if abs(equity_change) > 1e-9:
            lines.append({"label": "زيادة / (انخفاض) في رأس المال وأسهم الخزينة", "amount": self.format_signed_amount(-equity_change), "amount_value": -equity_change})
            total += (-equity_change)

        financing_costs = 0.0
        for row in rows:
            if str(row.get("statement_tab") or "").strip() != "قائمة الدخل":
                continue
            sub = str(row.get("sub_tab") or "").strip()
            detail = str(row.get("detail_tab") or "").strip()
            if sub == "مصروفات تمويلية" or detail in {"فوائد وتمويل", "رسوم بنكية"}:
                _opening, closing = self._row_amounts(row)
                financing_costs += abs(closing)
        if abs(financing_costs) > 1e-9:
            lines.append({"label": "فوائد تمويل مدفوعة", "amount": self.format_signed_amount(-financing_costs), "amount_value": -financing_costs})
            total -= financing_costs

        return lines, total

    def _cash_balances(self, note_map: dict[str, dict[str, Any]]) -> tuple[float, float]:
        cash_note = note_map.get("cash-and-cash-equivalents") or {}
        opening = self.to_float(cash_note.get("opening_total_value"))
        closing = self.to_float(cash_note.get("closing_total_value"))
        return abs(opening), abs(closing)

    def build(self, standard_model: dict[str, Any] | None, notes_payload: dict[str, Any], income_statement: dict[str, Any]) -> dict[str, Any]:
        rows = (standard_model or {}).get("rows", []) if standard_model else []
        note_map = {note["key"]: note for note in notes_payload.get("financial_position", [])}
        income_summary = income_statement.get("summary", {})

        profit_before_tax = self.to_float(income_summary.get("profit_before_tax_value"))
        depreciation = self._collect_depreciation(rows)
        lt_provisions_movement = self._long_term_provisions_movement(rows)
        wc = self._working_capital_changes(note_map, rows)

        operating_lines: list[dict[str, Any]] = []
        def _add_operating(label: str, value: float) -> None:
            if abs(value) < 1e-9:
                return
            operating_lines.append({"label": label, "amount": self.format_signed_amount(value), "amount_value": value})

        _add_operating(income_summary.get("profit_before_tax_label") or "الربح قبل الزكاة", profit_before_tax)
        _add_operating("الإهلاك والاستهلاك", depreciation)
        _add_operating("صافي تغير مخصصات نهاية الخدمة والمخصصات الأخرى", lt_provisions_movement)

        receivables_flow = -wc["receivables"]
        inventory_flow = -wc["inventory"]
        payables_flow = wc["payables"]
        zakat_flow = wc["zakat"]

        _add_operating("التغير في الذمم المدينة التجارية والأرصدة الأخرى", receivables_flow)
        _add_operating("التغير في المخزون", inventory_flow)
        _add_operating("التغير في الذمم الدائنة التجارية والأرصدة الأخرى", payables_flow)
        _add_operating("التغير في مخصص الزكاة والضريبة", zakat_flow)

        operating_total = profit_before_tax + depreciation + lt_provisions_movement + receivables_flow + inventory_flow + payables_flow + zakat_flow

        investing_lines, investing_total = self._investing_section(rows, note_map)
        financing_lines, financing_total = self._financing_section(rows)

        net_change = operating_total + investing_total + financing_total
        cash_opening, cash_closing = self._cash_balances(note_map)
        cash_from_notes_change = cash_closing - cash_opening
        reconciliation_difference = cash_from_notes_change - net_change
        reconciliation_status = "متطابق" if abs(reconciliation_difference) < 1e-9 else ("قريب" if abs(reconciliation_difference) < 1.0 else "يحتاج مراجعة")

        return {
            "available": bool(standard_model and standard_model.get("available")),
            "statement_name": "قائمة التدفقات النقدية",
            "method": "غير مباشرة",
            "sections": [
                {"title": "الأنشطة التشغيلية", "lines": operating_lines, "total": self.format_signed_amount(operating_total), "total_value": operating_total},
                {"title": "الأنشطة الاستثمارية", "lines": investing_lines, "total": self.format_signed_amount(investing_total), "total_value": investing_total},
                {"title": "الأنشطة التمويلية", "lines": financing_lines, "total": self.format_signed_amount(financing_total), "total_value": financing_total},
            ],
            "summary": {
                "opening_cash": self.format_amount(cash_opening),
                "closing_cash": self.format_amount(cash_closing),
                "net_change": self.format_signed_amount(net_change),
                "expected_net_change": self.format_signed_amount(cash_from_notes_change),
                "reconciliation_difference": self.format_signed_amount(reconciliation_difference),
                "opening_cash_value": cash_opening,
                "closing_cash_value": cash_closing,
                "net_change_value": net_change,
                "expected_net_change_value": cash_from_notes_change,
                "reconciliation_difference_value": reconciliation_difference,
                "cash_opening": self.format_amount(cash_opening),
                "cash_opening_value": cash_opening,
                "cash_closing": self.format_amount(cash_closing),
                "cash_closing_value": cash_closing,
                "cash_from_notes_change": self.format_signed_amount(cash_from_notes_change),
                "cash_from_notes_change_value": cash_from_notes_change,
                "reconciliation_status": reconciliation_status,
                "operating_total": self.format_signed_amount(operating_total),
                "investing_total": self.format_signed_amount(investing_total),
                "financing_total": self.format_signed_amount(financing_total),
                "operating_total_value": operating_total,
                "investing_total_value": investing_total,
                "financing_total_value": financing_total,
            },
            "notes": [
                "تُعدّ القائمة بالطريقة غير المباشرة: تبدأ بالربح قبل الزكاة/الضريبة ثم تُضاف البنود غير النقدية وتسويات رأس المال العامل.",
                "الإهلاك والاستهلاك يُستخرج من صفوف قائمة الدخل المبوبة تحت detail_tab الاستهلاك بجميع مسمياتها.",
                "مخصصات نهاية الخدمة والمخصصات الأخرى طويلة الأجل: الزيادة تُعدّ مصروفًا غير نقدي وتُضاف، والنقصان يُطرح.",
                "المخزون يُحتسب مباشرة من صفوف النموذج المعياري المبوبة تحت detail_tab = مخزون عندما يكون هذا التبويب مستخدمًا.",
                "الأنشطة الاستثمارية تشمل: الأصول الثابتة من الإيضاح + الاستثمارات + المشروعات + العوائد الاستثمارية المقبوضة.",
                "الأنشطة التمويلية تشمل: تغيرات القروض طويلة الأجل + تغيرات رأس المال + فوائد التمويل المدفوعة.",
                "يُعرض رصيد النقد أول المدة وآخر المدة من إيضاح النقد رقم (4) كخط مطابقة للتحقق من صحة القائمة.",
            ],
        }
