from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from app.services.reporting.structured_odt_parts.renderers_parts.notes_renderers import ODTNotesRenderMixin
from app.services.reporting.structured_odt_parts.renderers_parts.table_renderers import ODTTableRenderMixin


class ODTBlockRenderMixin(ODTTableRenderMixin, ODTNotesRenderMixin):
    def _build_rendered_blocks(self, engagement_file, workspace: dict[str, Any]) -> dict[str, str]:
        notes_payload = workspace.get("notes_payload", {})
        balance_sheet = workspace.get("balance_sheet", {})
        cover = "".join(
            [
                self._p("القوائم المالية الأولية", "PTitle"),
                self._p(getattr(engagement_file, "client_name", "") or "-", "PHeading1"),
                self._p(f'الفترة المالية المنتهية في {getattr(engagement_file, "fiscal_year_label", "") or "-"}', "PHeading2"),
                self._p(f'الإطار: {getattr(engagement_file, "reporting_framework", "") or "-"} | لغة التقرير: {getattr(engagement_file, "report_language", "") or "-"}', "PMuted"),
                self._p(
                    f'إجمالي الأصول: {self._display(balance_sheet.get("summary", {}).get("assets_total"))} | '
                    f'إجمالي الخصوم وحقوق الملكية: {self._display(balance_sheet.get("summary", {}).get("liabilities_and_equity_total"))} | '
                    f'حالة المعادلة: {self._display(balance_sheet.get("summary", {}).get("equation_status"))}',
                    "PBodyStrong",
                ),
            ]
        )

        balance_block = "".join([
            self._page_break(),
            self._p("قائمة المركز المالي", "PHeading1"),
            self._p("البيان ← الإيضاح ← نهاية الفترة مع سنة المقارنة عند تفعيلها.", "PMuted"),
            self._render_balance_sheet_table(workspace),
        ])
        income_block = "".join([
            self._page_break(),
            self._p("قائمة الربح أو الخسارة", "PHeading1"),
            self._p("ترتيب العرض: تشغيلية، استثمارية، تمويلية، ثم النتيجة النهائية وفق البناء الحالي.", "PMuted"),
            self._render_income_statement_table(workspace),
        ])
        equity_block = "".join([
            self._page_break(),
            self._p("قائمة التغيرات في حقوق الملكية", "PHeading1"),
            self._p("هذه الصفحة ما زالت تأسيسية في هذه النسخة، لكنها تدخل ضمن بنية الإخراج القياسية.", "PMuted"),
            self._render_simple_statement_table("Equity", workspace.get("equity_statement", {})),
        ])
        cash_flow_block = "".join([
            self._page_break(),
            self._p("قائمة التدفقات النقدية", "PHeading1"),
            self._p("إخراج تأسيسي لهيكل التدفقات النقدية ضمن حزمة ODT.", "PMuted"),
            self._render_simple_statement_table("CashFlow", workspace.get("cash_flow", {})),
        ])
        profit_tab_block = "".join([
            self._page_break(),
            self._p("تبويب الربح", "PHeading1"),
            self._p("يعرض الربح المحاسبي الرسمي قبل التعديلات الزكوية.", "PMuted"),
            self._render_key_value_table("ProfitTab", "الربح المحاسبي", workspace.get("profit_tab", {}).get("lines", [])),
        ])
        adjusted_profit_block = "".join([
            self._page_break(),
            self._p("تبويب الربح المعدل", "PHeading1"),
            self._p("يفصل بين الربح المحاسبي والإضافات والحسومات الزكوية وصولاً إلى الربح المعدل.", "PMuted"),
            self._render_key_value_table("AdjustedProfitSummary", "ملخص الربح المعدل", [
                {"label": "صافي الربح المحاسبي", "amount": workspace.get("adjusted_profit", {}).get("accounting_net_profit")},
                {"label": "إجمالي الإضافات", "amount": workspace.get("adjusted_profit", {}).get("additions_total")},
                {"label": "إجمالي الحسومات", "amount": workspace.get("adjusted_profit", {}).get("deductions_total")},
                {"label": "صافي الربح المعدل", "amount": workspace.get("adjusted_profit", {}).get("adjusted_profit"), "emphasis": "main"},
            ]),
        ])
        zakat_bridge_block = "".join([
            self._page_break(),
            self._p("ملخص الوعاء والزكاة", "PHeading1"),
            self._p("يعرض هذا القسم أهم جسور الربط بين الربح المعدل والوعاء الزكوي والزكاة المعترف بها في المركز المالي.", "PMuted"),
            self._render_key_value_table("ZakatBridge", "ملخص الوعاء الزكوي", [
                {"label": "إجمالي الإضافات الوعائية", "amount": workspace.get("zakat_base", {}).get("additions_total")},
                {"label": "إجمالي الحسومات الوعائية", "amount": workspace.get("zakat_base", {}).get("deductions_total")},
                {"label": "الوعاء قبل الحد الأدنى", "amount": workspace.get("zakat_base", {}).get("zakat_base_before_minimum")},
                {"label": "الوعاء النهائي", "amount": workspace.get("zakat_base", {}).get("zakat_base_final")},
                {"label": "الزكاة المعترف بها بالمركز المالي", "amount": workspace.get("zakat_base", {}).get("zakat_due_recognized_in_bs"), "emphasis": "main"},
            ]),
        ])
        export_meta_block = "".join([
            self._page_break(),
            self._p("بيانات الإخراج", "PHeading1"),
            self._p(f'رمز القالب: {self.TEMPLATE_CODE}', "PBody"),
            self._p('محرك الإخراج: structured-odt-v1', "PBody"),
            self._p(f'تاريخ التوليد: {datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")}', "PBody"),
        ])
        return {
            self.BLOCK_MARKERS["cover"]: cover,
            self.BLOCK_MARKERS["balance_sheet"]: balance_block,
            self.BLOCK_MARKERS["income_statement"]: income_block,
            self.BLOCK_MARKERS["equity_statement"]: equity_block,
            self.BLOCK_MARKERS["cash_flow"]: cash_flow_block,
            self.BLOCK_MARKERS["profit_tab"]: profit_tab_block,
            self.BLOCK_MARKERS["adjusted_profit"]: adjusted_profit_block,
            self.BLOCK_MARKERS["zakat_bridge"]: zakat_bridge_block,
            self.BLOCK_MARKERS["financial_position_notes"]: self._render_notes_block(workspace.get("notes_payload", {}).get("financial_position", []), "إيضاحات المركز المالي", notes_payload),
            self.BLOCK_MARKERS["income_statement_notes"]: self._render_notes_block(workspace.get("notes_payload", {}).get("income_statement", []), "إيضاحات قائمة الدخل", notes_payload),
            self.BLOCK_MARKERS["export_meta"]: export_meta_block,
        }
