from __future__ import annotations

import unittest
import zipfile
from pathlib import Path
from types import SimpleNamespace

from app.services.odt_export_service import ODTExportService
from app.services.statements.balance_sheet_builder import BalanceSheetBuilder


class BalanceSheetBuilderTests(unittest.TestCase):
    def setUp(self) -> None:
        self.builder = BalanceSheetBuilder()

    def test_comparative_total_and_income_link_are_applied(self) -> None:
        standard_model = {
            "available": True,
            "rows": [
                {"statement_tab": "المركز المالي", "main_tab": "الأصول", "sub_tab": "متداولة", "detail_tab": "نقدية", "opening_balance": 120, "opening_side": "مدين", "closing_balance": 140, "closing_side": "مدين"},
                {"statement_tab": "المركز المالي", "main_tab": "الخصوم", "sub_tab": "متداولة", "detail_tab": "موردون", "opening_balance": 40, "opening_side": "دائن", "closing_balance": 50, "closing_side": "دائن"},
                {"statement_tab": "المركز المالي", "main_tab": "حقوق الملكية", "sub_tab": "رأس المال", "detail_tab": "رأس المال", "opening_balance": 80, "opening_side": "دائن", "closing_balance": 80, "closing_side": "دائن"},
            ],
        }
        income_statement = {"summary": {"net_profit_value": 10.0, "profit_before_tax_value": 10.0, "tax_charge_value": 0.0, "net_profit": "10", "profit_before_tax": "10", "tax_charge": ""}}
        payload = self.builder.build(standard_model, {}, income_statement, retained_method="after_zakat_direct")

        self.assertEqual(payload["summary"]["opening_liabilities_and_equity_total"], "120")
        self.assertEqual(payload["summary"]["liabilities_and_equity_total"], "140")
        self.assertEqual(payload["summary"]["equation_status"], "متوازن")
        retained_group = next(group for section in payload["sections"] if section["title"] == "حقوق الملكية" for group in section["groups"] if group["title"] == "أرباح مبقاة")
        self.assertEqual(len(retained_group["lines"]), 1)
        self.assertEqual(retained_group["lines"][0]["label"], "أرباح (خسائر) مبقاة")
        self.assertEqual(retained_group["lines"][0]["closing_total"], "10")

    def test_before_zakat_method_can_inject_tax_liability_when_needed(self) -> None:
        standard_model = {
            "available": True,
            "rows": [
                {"statement_tab": "المركز المالي", "main_tab": "الأصول", "sub_tab": "متداولة", "detail_tab": "نقدية", "opening_balance": 120, "opening_side": "مدين", "closing_balance": 180, "closing_side": "مدين"},
                {"statement_tab": "المركز المالي", "main_tab": "الخصوم", "sub_tab": "متداولة", "detail_tab": "موردون", "opening_balance": 40, "opening_side": "دائن", "closing_balance": 50, "closing_side": "دائن"},
                {"statement_tab": "المركز المالي", "main_tab": "حقوق الملكية", "sub_tab": "رأس المال", "detail_tab": "رأس المال", "opening_balance": 80, "opening_side": "دائن", "closing_balance": 80, "closing_side": "دائن"},
            ],
        }
        income_statement = {"summary": {"net_profit_value": 30.0, "profit_before_tax_value": 40.0, "tax_charge_value": 10.0, "net_profit": "30", "profit_before_tax": "40", "tax_charge": "10"}}
        payload = self.builder.build(standard_model, {}, income_statement, retained_method="before_zakat_with_zakat_liability")

        self.assertEqual(payload["summary"]["liabilities_and_equity_total"], "180")
        self.assertEqual(payload["summary"]["equation_status"], "متوازن")
        self.assertEqual(payload["retained_earnings_hint"]["selected_scenario_code"], "retained-link-with-tax-liability")
        liabilities_group = next(group for section in payload["sections"] if section["title"] == "الخصوم" for group in section["groups"] if group["title"] == "متداولة")
        tax_line = next(line for line in liabilities_group["lines"] if line["label"] == "زكاة وضريبة")
        self.assertEqual(tax_line["closing_total"], "10")

    def test_existing_retained_lines_are_collapsed_to_single_line(self) -> None:
        standard_model = {
            "available": True,
            "rows": [
                {"statement_tab": "المركز المالي", "main_tab": "الأصول", "sub_tab": "متداولة", "detail_tab": "نقدية", "opening_balance": 100, "opening_side": "مدين", "closing_balance": 115, "closing_side": "مدين"},
                {"statement_tab": "المركز المالي", "main_tab": "الخصوم", "sub_tab": "متداولة", "detail_tab": "موردون", "opening_balance": 20, "opening_side": "دائن", "closing_balance": 20, "closing_side": "دائن"},
                {"statement_tab": "المركز المالي", "main_tab": "حقوق الملكية", "sub_tab": "رأس المال", "detail_tab": "رأس المال", "opening_balance": 60, "opening_side": "دائن", "closing_balance": 60, "closing_side": "دائن"},
                {"statement_tab": "المركز المالي", "main_tab": "حقوق الملكية", "sub_tab": "أرباح مبقاة", "detail_tab": "نتائج سابقة", "opening_balance": 20, "opening_side": "دائن", "closing_balance": 20, "closing_side": "دائن"},
            ],
        }
        income_statement = {"summary": {"net_profit_value": 15.0, "profit_before_tax_value": 15.0, "tax_charge_value": 0.0, "net_profit": "15", "profit_before_tax": "15", "tax_charge": ""}}
        payload = self.builder.build(standard_model, {}, income_statement, retained_method="after_zakat_direct")
        retained_group = next(group for section in payload["sections"] if section["title"] == "حقوق الملكية" for group in section["groups"] if group["title"] == "أرباح مبقاة")
        self.assertEqual(len(retained_group["lines"]), 1)
        self.assertEqual(retained_group["lines"][0]["opening_total"], "20")
        self.assertEqual(retained_group["lines"][0]["closing_total"], "35")


class ODTExportServiceTests(unittest.TestCase):
    def test_export_generates_odt_with_rendered_content(self) -> None:
        service = ODTExportService()
        template_path = service.ensure_default_template(service.TEMPLATE_CODE)
        self.assertTrue(template_path.exists())

        workspace = {
            "available": True,
            "notes_payload": {
                "show_comparative": True,
                "fiscal_year_label": "31/12/2025",
                "comparative_label": "31/12/2024",
                "financial_position": [],
                "income_statement": [],
            },
            "balance_sheet": {
                "summary": {
                    "assets_total": "140",
                    "liabilities_and_equity_total": "140",
                    "equation_status": "متوازن",
                    "opening_liabilities_and_equity_total": "120",
                },
                "sections": [
                    {
                        "title": "الأصول",
                        "closing_total": "140",
                        "opening_total": "120",
                        "groups": [
                            {
                                "title": "متداولة",
                                "closing_total": "140",
                                "opening_total": "120",
                                "lines": [
                                    {"label": "نقدية", "note_ref": "4", "closing_total": "140", "opening_total": "120"},
                                ],
                            }
                        ],
                    }
                ],
            },
            "income_statement": {
                "rows": [
                    {"type": "section", "label": "النتيجة النهائية"},
                    {"type": "total", "label": "صافي الربح", "note_ref": "", "closing_amount": "10", "opening_amount": "8"},
                ],
            },
            "equity_statement": {"sections": []},
            "cash_flow": {"sections": []},
        }
        engagement_file = SimpleNamespace(id=99, client_name="عميل اختبار", fiscal_year_label="31/12/2025", reporting_framework="SOCPA_IFRS", report_language="ar")
        output_path = service.export_financial_statements_odt(engagement_file, workspace)
        self.assertTrue(output_path.exists())

        with zipfile.ZipFile(output_path, "r") as archive:
            content_xml = archive.read("content.xml").decode("utf-8")
        self.assertIn("عميل اختبار", content_xml)
        self.assertIn("قائمة المركز المالي", content_xml)
        self.assertIn("صافي الربح", content_xml)
        self.assertNotIn("<!--BLOCK:", content_xml)


if __name__ == "__main__":
    unittest.main()
