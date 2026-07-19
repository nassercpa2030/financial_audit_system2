from __future__ import annotations

from typing import Any

from ..base import StatementFormattingMixin


class StatementCrossCheckService(StatementFormattingMixin):
    def _check_payload(
        self,
        *,
        code: str,
        label: str,
        status: str,
        message: str,
        expected_value: float | None = None,
        actual_value: float | None = None,
        difference_value: float | None = None,
        severity: str = "critical",
        details: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        return {
            "code": code,
            "label": label,
            "status": status,
            "severity": severity,
            "message": message,
            "expected": self.format_signed_amount(expected_value) if expected_value is not None else "",
            "actual": self.format_signed_amount(actual_value) if actual_value is not None else "",
            "difference": self.format_signed_amount(difference_value) if difference_value is not None else "",
            "expected_value": expected_value,
            "actual_value": actual_value,
            "difference_value": difference_value,
            "details": details or {},
        }

    def _find_equity_row(self, equity_statement: dict[str, Any], label: str, row_code: str | None = None) -> dict[str, Any] | None:
        if row_code:
            return next((row for row in equity_statement.get("rows", []) if str(row.get("row_code") or "") == row_code), None)
        return next((row for row in equity_statement.get("rows", []) if str(row.get("label") or "") == label), None)

    def _note_map(self, notes_payload: dict[str, Any]) -> dict[str, dict[str, Any]]:
        items = [*notes_payload.get("financial_position", []), *notes_payload.get("income_statement", [])]
        return {str(note.get("key") or ""): note for note in items}

    def _line_amount(self, cash_flow: dict[str, Any], section_title: str, line_labels: str | tuple[str, ...]) -> float | None:
        labels = (line_labels,) if isinstance(line_labels, str) else tuple(line_labels)
        for section in cash_flow.get("sections", []):
            if str(section.get("title") or "") != section_title:
                continue
            for line in section.get("lines", []):
                if str(line.get("label") or "") in labels:
                    value = line.get("amount_value")
                    if value is None:
                        value = self.to_float(line.get("amount") or 0.0)
                    return self.to_float(value)
        return None

    def _note_change(self, note_map: dict[str, dict[str, Any]], key: str) -> float:
        note = note_map.get(key) or {}
        return self.to_float(note.get("closing_total_value")) - self.to_float(note.get("opening_total_value"))

    def _income_to_equity_check(self, income_statement: dict[str, Any], equity_statement: dict[str, Any]) -> dict[str, Any]:
        net_profit = self.to_float(income_statement.get("summary", {}).get("net_profit_value"))
        profit_row = self._find_equity_row(equity_statement, "صافي ربح / (خسارة) السنة", "net-profit-for-year")
        if not profit_row:
            profit_row = self._find_equity_row(equity_statement, "صافي ربح / (خسارة) السنة")
        if not profit_row:
            return self._check_payload(
                code="income-to-equity",
                label="صافي الربح ↔ صف الربح في حقوق الملكية",
                status="missing",
                message="تعذر العثور على صف صافي ربح/(خسارة) السنة داخل قائمة التغيرات في حقوق الملكية.",
                expected_value=net_profit,
                severity="critical",
            )
        actual = self.to_float((profit_row.get("raw_values") or {}).get("retained_earnings"))
        diff = actual - net_profit
        status = "passed" if abs(diff) <= 0.01 else "failed"
        message = "صافي الربح مرتبط بشكل صحيح مع الأرباح المبقاة." if status == "passed" else "صافي الربح في قائمة الدخل لا يطابق الحركة المرحّلة إلى الأرباح المبقاة."
        return self._check_payload(
            code="income-to-equity",
            label="صافي الربح ↔ صف الربح في حقوق الملكية",
            status=status,
            message=message,
            expected_value=net_profit,
            actual_value=actual,
            difference_value=diff,
            severity="critical",
        )

    def _cash_to_balance_checks(self, cash_flow: dict[str, Any], notes_payload: dict[str, Any]) -> list[dict[str, Any]]:
        note_map = self._note_map(notes_payload)
        checks: list[dict[str, Any]] = []
        cash_opening = self.to_float(cash_flow.get("summary", {}).get("opening_cash_value"))
        cash_closing = self.to_float(cash_flow.get("summary", {}).get("closing_cash_value"))
        note_opening = self.to_float((note_map.get("cash-and-cash-equivalents") or {}).get("opening_total_value"))
        note_closing = self.to_float((note_map.get("cash-and-cash-equivalents") or {}).get("closing_total_value"))
        for phase, expected, actual in (
            ("افتتاحي", note_opening, cash_opening),
            ("ختامي", note_closing, cash_closing),
        ):
            diff = actual - expected
            checks.append(
                self._check_payload(
                    code=f"cash-balance-{phase}",
                    label=f"النقد في التدفقات ↔ النقد في المركز المالي ({phase})",
                    status="passed" if abs(diff) <= 0.01 else "failed",
                    message="مطابقة النقد سليمة." if abs(diff) <= 0.01 else "أرصدة النقد في قائمة التدفقات لا تطابق إيضاح النقد وما في حكمه.",
                    expected_value=expected,
                    actual_value=actual,
                    difference_value=diff,
                    severity="critical",
                )
            )

        receivables_expected = -(
            self._note_change(note_map, "trade-receivables")
            + self._note_change(note_map, "other-receivables")
        )
        receivables_actual = self._line_amount(cash_flow, "الأنشطة التشغيلية", ("التغير في الذمم المدينة والأرصدة الأخرى", "التغير في الذمم المدينة التجارية والأرصدة الأخرى"))
        if receivables_actual is not None:
            diff = receivables_actual - receivables_expected
            checks.append(
                self._check_payload(
                    code="working-capital-receivables",
                    label="التدفقات ↔ التغير في الذمم المدينة",
                    status="passed" if abs(diff) <= 0.01 else "warning",
                    message="ربط الذمم المدينة في التدفقات سليم." if abs(diff) <= 0.01 else "سطر الذمم المدينة في التدفقات لا يطابق التغير المستنتج من الإيضاحات.",
                    expected_value=receivables_expected,
                    actual_value=receivables_actual,
                    difference_value=diff,
                    severity="warning",
                )
            )

        payables_expected = (
            self._note_change(note_map, "trade-payables")
            + self._note_change(note_map, "other-payables")
            + self._note_change(note_map, "zakat-provision")
        )
        payables_actual = self._line_amount(cash_flow, "الأنشطة التشغيلية", ("التغير في الذمم الدائنة والأرصدة الأخرى", "التغير في الذمم الدائنة التجارية والأرصدة الأخرى"))
        if payables_actual is not None:
            diff = payables_actual - payables_expected
            checks.append(
                self._check_payload(
                    code="working-capital-payables",
                    label="التدفقات ↔ التغير في الذمم الدائنة",
                    status="passed" if abs(diff) <= 0.01 else "warning",
                    message="ربط الذمم الدائنة في التدفقات سليم." if abs(diff) <= 0.01 else "سطر الذمم الدائنة في التدفقات لا يطابق التغير المستنتج من الإيضاحات.",
                    expected_value=payables_expected,
                    actual_value=payables_actual,
                    difference_value=diff,
                    severity="warning",
                )
            )

        ppe_expected = -(self._note_change(note_map, "property-plant-equipment"))
        ppe_actual = self._line_amount(cash_flow, "الأنشطة الاستثمارية", ("صافي التغير في الأصول الثابتة", "صافي التغير في الممتلكات والآلات والمعدات"))
        if ppe_actual is not None:
            diff = ppe_actual - ppe_expected
            checks.append(
                self._check_payload(
                    code="investing-ppe",
                    label="التدفقات ↔ التغير في الأصول الثابتة",
                    status="passed" if abs(diff) <= 0.01 else "warning",
                    message="ربط الأصول الثابتة في التدفقات سليم." if abs(diff) <= 0.01 else "حركة الأصول الثابتة في التدفقات لا تطابق التغير المستنتج من الإيضاح.",
                    expected_value=ppe_expected,
                    actual_value=ppe_actual,
                    difference_value=diff,
                    severity="warning",
                )
            )
        return checks

    def _zakat_to_equity_and_balance_checks(self, zakat: dict[str, Any], zakat_base: dict[str, Any], equity_statement: dict[str, Any], notes_payload: dict[str, Any]) -> list[dict[str, Any]]:
        checks: list[dict[str, Any]] = []
        note_map = self._note_map(notes_payload)
        recognized = self.to_float(zakat_base.get("zakat_due_recognized_in_bs_value"))
        provision_closing = abs(self.to_float((note_map.get("zakat-provision") or {}).get("closing_total_value")))
        diff = recognized - provision_closing
        checks.append(
            self._check_payload(
                code="zakat-to-balance-sheet",
                label="الزكاة المعترف بها ↔ مخصص الزكاة في المركز المالي",
                status="passed" if abs(diff) <= 0.01 else "failed",
                message="رصيد الزكاة المعترف به يطابق المخصص المعروض في المركز المالي." if abs(diff) <= 0.01 else "الزكاة المعترف بها لا تطابق رصيد مخصص الزكاة في المركز المالي.",
                expected_value=provision_closing,
                actual_value=recognized,
                difference_value=diff,
                severity="critical",
            )
        )

        opening_row = self._find_equity_row(equity_statement, "رصيد بداية العام")
        if not opening_row:
            checks.append(
                self._check_payload(
                    code="zakat-opening-equity",
                    label="مكونات الوعاء الزكوي ↔ رصيد بداية العام في حقوق الملكية",
                    status="missing",
                    message="تعذر العثور على رصيد بداية العام داخل قائمة التغيرات في حقوق الملكية.",
                    severity="warning",
                )
            )
            return checks

        raw_values = opening_row.get("raw_values") or {}
        equity_opening_for_zakat = (
            self.to_float(raw_values.get("capital"))
            + self.to_float(raw_values.get("share_premium"))
            + self.to_float(raw_values.get("statutory_reserve"))
            + self.to_float(raw_values.get("other_reserves"))
            + self.to_float(raw_values.get("retained_earnings"))
        )
        zakat_equity_opening = 0.0
        for row in zakat_base.get("additions", []):
            if row.get("label") in {"رأس المال أول المدة", "الأرباح المبقاة أول المدة", "الاحتياطيات أول المدة", "علاوة الإصدار"}:
                zakat_equity_opening += self.to_float(row.get("amount_value"))
        diff = zakat_equity_opening - equity_opening_for_zakat
        checks.append(
            self._check_payload(
                code="zakat-to-opening-equity",
                label="مكونات الوعاء الزكوي ↔ رصيد بداية حقوق الملكية",
                status="passed" if abs(diff) <= 0.01 else "warning",
                message="مكونات الوعاء الزكوي المأخوذة من حقوق الملكية تتوافق مع رصيد بداية العام." if abs(diff) <= 0.01 else "مكونات حقوق الملكية المستخدمة في الوعاء الزكوي لا تطابق رصيد بداية العام في قائمة التغيرات.",
                expected_value=equity_opening_for_zakat,
                actual_value=zakat_equity_opening,
                difference_value=diff,
                severity="warning",
            )
        )

        closing_row = self._find_equity_row(equity_statement, "رصيد نهاية العام")
        if closing_row:
            closing_values = closing_row.get("raw_values") or {}
            fair_value_closing = self.to_float(closing_values.get("fair_value_reserve"))
            zakat_fair_value_exclusion = 0.0
            treasury_closing = abs(self.to_float(closing_values.get("treasury_shares")))
            zakat_treasury_exclusion = 0.0
            for row in zakat_base.get("deductions", []):
                if row.get("label") == "احتياطي القيمة العادلة المستبعد":
                    zakat_fair_value_exclusion = self.to_float(row.get("amount_value"))
                elif row.get("label") == "أسهم الخزينة":
                    zakat_treasury_exclusion = self.to_float(row.get("amount_value"))

            fair_value_diff = zakat_fair_value_exclusion - fair_value_closing
            checks.append(
                self._check_payload(
                    code="zakat-fair-value-exclusion",
                    label="الزكاة ↔ احتياطي القيمة العادلة المستبعد",
                    status="passed" if abs(fair_value_diff) <= 0.01 else "warning",
                    message="استبعاد احتياطي القيمة العادلة من الوعاء الزكوي يطابق الرصيد الختامي في حقوق الملكية." if abs(fair_value_diff) <= 0.01 else "قيمة احتياطي القيمة العادلة المستبعدة زكويًا لا تطابق الرصيد الختامي الظاهر في حقوق الملكية.",
                    expected_value=fair_value_closing,
                    actual_value=zakat_fair_value_exclusion,
                    difference_value=fair_value_diff,
                    severity="warning",
                )
            )

            treasury_diff = zakat_treasury_exclusion - treasury_closing
            checks.append(
                self._check_payload(
                    code="zakat-treasury-share-exclusion",
                    label="الزكاة ↔ أسهم الخزينة المستبعدة",
                    status="passed" if abs(treasury_diff) <= 0.01 else "warning",
                    message="استبعاد أسهم الخزينة من الوعاء الزكوي يطابق الرصيد الختامي في حقوق الملكية." if abs(treasury_diff) <= 0.01 else "قيمة أسهم الخزينة المستبعدة زكويًا لا تطابق الرصيد الختامي الظاهر في حقوق الملكية.",
                    expected_value=treasury_closing,
                    actual_value=zakat_treasury_exclusion,
                    difference_value=treasury_diff,
                    severity="warning",
                )
            )
        return checks

    def build(
        self,
        *,
        income_statement: dict[str, Any],
        balance_sheet: dict[str, Any],
        equity_statement: dict[str, Any],
        cash_flow: dict[str, Any],
        notes_payload: dict[str, Any],
        zakat: dict[str, Any],
        zakat_base: dict[str, Any],
    ) -> dict[str, Any]:
        checks = [self._income_to_equity_check(income_statement, equity_statement)]
        checks.extend(self._cash_to_balance_checks(cash_flow, notes_payload))
        checks.extend(self._zakat_to_equity_and_balance_checks(zakat, zakat_base, equity_statement, notes_payload))

        passed = [item for item in checks if item.get("status") == "passed"]
        failed = [item for item in checks if item.get("status") == "failed"]
        warnings = [item for item in checks if item.get("status") == "warning"]
        missing = [item for item in checks if item.get("status") == "missing"]

        status = "passed"
        if failed:
            status = "failed"
        elif warnings or missing:
            status = "needs-review"

        return {
            "status": status,
            "checks": checks,
            "summary": {
                "total_checks": len(checks),
                "passed_count": len(passed),
                "failed_count": len(failed),
                "warning_count": len(warnings),
                "missing_count": len(missing),
                "cross_check_ok": not failed,
            },
        }
