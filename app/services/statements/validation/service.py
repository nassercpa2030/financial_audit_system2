from __future__ import annotations

from typing import Any

from ..base import StatementFormattingMixin


class FinancialStatementsValidator(StatementFormattingMixin):
    def _error(self, code: str, message: str, *, severity: str = "critical") -> dict[str, str]:
        return {"code": code, "message": message, "severity": severity}

    def validate(
        self,
        *,
        balance_sheet: dict[str, Any],
        income_statement: dict[str, Any],
        equity_statement: dict[str, Any],
        cash_flow: dict[str, Any],
        notes_payload: dict[str, Any],
        fixed_assets: dict[str, Any],
        zakat: dict[str, Any],
        general_disclosures: dict[str, Any],
        supplementary_disclosures: dict[str, Any],
        statement_linkage: dict[str, Any],
        cross_checks: dict[str, Any],
    ) -> dict[str, Any]:
        errors: list[dict[str, str]] = []
        warnings: list[dict[str, str]] = []

        bs_summary = balance_sheet.get("summary", {})
        if abs(self.to_float(bs_summary.get("equation_difference_value"))) > 0.01:
            errors.append(self._error("balance-sheet-equation", "قائمة المركز المالي غير متوازنة بين الأصول والخصوم وحقوق الملكية."))

        equity_summary = equity_statement.get("summary", {})
        if str(equity_summary.get("bridge_status") or "") != "متطابق":
            errors.append(self._error("equity-bridge", "قائمة التغيرات في حقوق الملكية لا تطابق إجمالي حقوق الملكية في قائمة المركز المالي."))

        cash_summary = cash_flow.get("summary", {})
        if abs(self.to_float(cash_summary.get("reconciliation_difference_value"))) > 0.01:
            errors.append(self._error("cash-flow-reconciliation", "صافي التغير في قائمة التدفقات النقدية لا يطابق الفرق بين رصيد النقد أول وآخر الفترة."))

        fixed_assets_total = self.to_float(fixed_assets.get("summary", {}).get("net_book_closing_value"))
        if abs(fixed_assets_total) < 1e-9:
            fixed_assets_total = sum(self.to_float(row.get("net_book_closing_value")) for row in fixed_assets.get("rows", []))
        ppe_note = next((note for note in notes_payload.get("financial_position", []) if note.get("key") == "property-plant-equipment"), {})
        ppe_note_total = abs(self.to_float(ppe_note.get("closing_total_value")))
        if fixed_assets.get("rows") and abs(fixed_assets_total - ppe_note_total) > 0.01:
            warnings.append(self._error("fixed-assets-note-mismatch", "إجمالي إيضاح الأصول الثابتة لا يطابق إجمالي الإيضاح التجميعي المرتبط به.", severity="warning"))

        general_count = int(general_disclosures.get("summary", {}).get("count") or 0)
        if general_count < 3:
            warnings.append(self._error("general-disclosures", "الإيضاحات التمهيدية غير مكتملة بعد.", severity="warning"))

        supplementary_count = int(supplementary_disclosures.get("summary", {}).get("count") or 0)
        if supplementary_count < 4:
            warnings.append(self._error("supplementary-disclosures", "الإيضاحات الإضافية الجوهرية تحتاج استكمال أو تحسين في التبويب.", severity="warning"))

        related_parties_note = next((note for note in supplementary_disclosures.get("notes", []) if note.get("key") == "related-parties"), None)
        if not related_parties_note or not related_parties_note.get("available"):
            warnings.append(self._error("related-parties-disclosure", "إيضاح الأطراف ذات العلاقة غير متوفر أو غير مكتمل.", severity="warning"))

        eos_note = next((note for note in supplementary_disclosures.get("notes", []) if note.get("key") == "end-of-service-benefits"), None)
        if not eos_note or not eos_note.get("available"):
            warnings.append(self._error("end-of-service-disclosure", "إيضاح مكافأة نهاية الخدمة غير متوفر أو غير مكتمل.", severity="warning"))

        zakat_due = self.to_float(zakat.get("zakat_due_recognized_in_bs_value"))
        if zakat.get("available") and zakat_due < 0:
            errors.append(self._error("zakat-recognition", "الرصيد المعترف به للزكاة في المركز المالي لا يجب أن يكون سالبًا."))

        cross_check_summary = cross_checks.get("summary", {})
        failed_cross_checks = [item for item in cross_checks.get("checks", []) if item.get("status") == "failed"]
        warning_cross_checks = [item for item in cross_checks.get("checks", []) if item.get("status") in {"warning", "missing"}]
        for item in failed_cross_checks:
            errors.append(self._error(str(item.get("code") or "cross-check"), str(item.get("message") or "فشل تحقق متقاطع بين القوائم."), severity=str(item.get("severity") or "critical")))
        for item in warning_cross_checks:
            warnings.append(self._error(str(item.get("code") or "cross-check-warning"), str(item.get("message") or "يوجد تحقق متقاطع يحتاج مراجعة."), severity="warning"))

        linkage_summary = statement_linkage.get("summary", {})
        mismatch_count = int(linkage_summary.get("mismatch_count") or 0)
        missing_link_count = int(linkage_summary.get("missing_link_count") or 0)
        orphaned_line_count = int(linkage_summary.get("orphaned_line_count") or 0)
        if mismatch_count:
            errors.append(self._error("statement-note-linkage-mismatch", "بعض الإيضاحات لا تطابق الأرصدة المعروضة في القوائم المالية المرتبطة بها."))
        if missing_link_count:
            warnings.append(self._error("statement-note-linkage-missing", "بعض الإيضاحات تحتوي بيانات لكن دون ربط ظاهر مع سطر مقابل داخل القوائم.", severity="warning"))
        if orphaned_line_count:
            warnings.append(self._error("statement-lines-without-links", "توجد أسطر ظاهرة في القوائم مرتبطة بإيضاحات لكن لم تُربط بنتيجة إيضاح مطابقة حتى الآن.", severity="warning"))

        net_profit = self.to_float(income_statement.get("summary", {}).get("net_profit_value"))
        if abs(net_profit) < 1e-9:
            warnings.append(self._error("net-profit-zero", "صافي الربح النهائي يساوي صفرًا؛ تأكد من اكتمال التبويب أو صحة البيانات.", severity="warning"))

        status = "failed" if errors else "needs-review" if warnings else "passed"
        return {
            "status": status,
            "errors": errors,
            "warnings": warnings,
            "summary": {
                "errors_count": len(errors),
                "warnings_count": len(warnings),
                "issues_count": len(errors) + len(warnings),
                "balance_sheet_ok": abs(self.to_float(bs_summary.get("equation_difference_value"))) <= 0.01,
                "cash_flow_ok": abs(self.to_float(cash_summary.get("reconciliation_difference_value"))) <= 0.01,
                "equity_ok": str(equity_summary.get("bridge_status") or "") == "متطابق",
                "statement_linkage_ok": mismatch_count == 0 and missing_link_count == 0 and orphaned_line_count == 0,
                "statement_linkage_missing": missing_link_count,
                "orphaned_statement_lines": orphaned_line_count,
                "cross_checks_total": int(cross_check_summary.get("total_checks") or 0),
                "cross_checks_failed": int(cross_check_summary.get("failed_count") or 0),
                "cross_checks_warning": int(cross_check_summary.get("warning_count") or 0),
                "cross_checks_missing": int(cross_check_summary.get("missing_count") or 0),
                "cross_checks_ok": bool(cross_check_summary.get("cross_check_ok")),
            },
        }
