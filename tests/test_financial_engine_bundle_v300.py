from __future__ import annotations

import unittest
from datetime import date
from types import SimpleNamespace

from app.services.statements.equity.builder import EquityStatementBuilder
from app.services.statements.income.builder import IncomeStatementIFRS18Builder
from app.services.statements.income.profit_tabs import ProfitTabBuilder
from app.services.statements.zakat.adjusted_profit_builder import AdjustedProfitBuilder
from app.services.statements.zakat.base_builder import ZakatBaseBuilder


class FinancialEngineBundleTests(unittest.TestCase):
    def setUp(self) -> None:
        self.standard_model = {
            "available": True,
            "rows": [
                {"statement_tab": "قائمة الدخل", "main_tab": "الإيرادات", "sub_tab": "إيرادات تشغيلية", "detail_tab": "إيرادات خدمات", "closing_balance": 300, "closing_side": "دائن", "opening_balance": 250, "opening_side": "دائن"},
                {"statement_tab": "قائمة الدخل", "main_tab": "المصروفات", "sub_tab": "تكلفة المبيعات", "detail_tab": "تكلفة تقديم الخدمة", "closing_balance": 120, "closing_side": "مدين", "opening_balance": 100, "opening_side": "مدين"},
                {"statement_tab": "قائمة الدخل", "main_tab": "المصروفات", "sub_tab": "مصروفات إدارية وعمومية", "detail_tab": "رواتب إدارية", "closing_balance": 40, "closing_side": "مدين", "opening_balance": 35, "opening_side": "مدين"},
                {"statement_tab": "قائمة الدخل", "main_tab": "الإيرادات", "sub_tab": "إيرادات أخرى", "detail_tab": "فوائد ودائع بنكية", "closing_balance": 10, "closing_side": "دائن", "opening_balance": 8, "opening_side": "دائن"},
                {"statement_tab": "قائمة الدخل", "main_tab": "الإيرادات", "sub_tab": "إيرادات أخرى", "detail_tab": "فوائد تمويل ممنوحة", "closing_balance": 2, "closing_side": "دائن", "opening_balance": 1, "opening_side": "دائن"},
                {"statement_tab": "قائمة الدخل", "main_tab": "المصروفات", "sub_tab": "مصروفات تمويلية", "detail_tab": "فوائد قروض", "closing_balance": 5, "closing_side": "مدين", "opening_balance": 4, "opening_side": "مدين"},
                {"statement_tab": "قائمة الدخل", "main_tab": "المصروفات", "sub_tab": "مصروفات أخرى", "detail_tab": "دين معدوم مشطوب", "closing_balance": 3, "closing_side": "مدين", "opening_balance": 0, "opening_side": "مدين"},
                {"statement_tab": "المركز المالي", "main_tab": "الأصول", "sub_tab": "متداولة", "detail_tab": "نقدية", "opening_balance": 150, "opening_side": "مدين", "closing_balance": 192, "closing_side": "مدين"},
                {"statement_tab": "المركز المالي", "main_tab": "الأصول", "sub_tab": "غير متداولة", "detail_tab": "أصول ثابتة", "opening_balance": 80, "opening_side": "مدين", "closing_balance": 75, "closing_side": "مدين"},
                {"statement_tab": "المركز المالي", "main_tab": "الخصوم", "sub_tab": "متداولة", "detail_tab": "موردون", "opening_balance": 30, "opening_side": "دائن", "closing_balance": 32, "closing_side": "دائن"},
                {"statement_tab": "المركز المالي", "main_tab": "الخصوم", "sub_tab": "غير متداولة", "detail_tab": "قرض طويل الأجل", "opening_balance": 50, "opening_side": "دائن", "closing_balance": 45, "closing_side": "دائن"},
                {"statement_tab": "المركز المالي", "main_tab": "الخصوم", "sub_tab": "غير متداولة", "detail_tab": "مخصص هبوط مخزون", "opening_balance": 10, "opening_side": "دائن", "closing_balance": 16, "closing_side": "دائن"},
                {"statement_tab": "المركز المالي", "main_tab": "حقوق الملكية", "sub_tab": "رأس المال", "detail_tab": "رأس المال", "opening_balance": 100, "opening_side": "دائن", "closing_balance": 100, "closing_side": "دائن"},
                {"statement_tab": "المركز المالي", "main_tab": "حقوق الملكية", "sub_tab": "احتياطي نظامي", "detail_tab": "الاحتياطي النظامي", "opening_balance": 10, "opening_side": "دائن", "closing_balance": 12, "closing_side": "دائن"},
                {"statement_tab": "المركز المالي", "main_tab": "حقوق الملكية", "sub_tab": "أرباح مبقاة", "detail_tab": "نتائج سابقة", "opening_balance": 40, "opening_side": "دائن", "closing_balance": 58, "closing_side": "دائن"},
                {"statement_tab": "المركز المالي", "main_tab": "حقوق الملكية", "sub_tab": "احتياطي قيمة عادلة", "detail_tab": "احتياطي القيمة العادلة", "opening_balance": 0, "opening_side": "دائن", "closing_balance": 5, "closing_side": "دائن"},
            ],
        }
        self.engagement = SimpleNamespace(
            tax_profile="zakat",
            retained_earnings_method="after_zakat_direct",
            period_end=date(2025, 12, 31),
            fiscal_year_label="31/12/2025",
            zakat_period_mode="normal",
            zakat_period_start_override=None,
        )

    def test_profit_and_adjusted_profit_builders(self) -> None:
        income = IncomeStatementIFRS18Builder().build(self.engagement, self.standard_model, {})
        profit_tab = ProfitTabBuilder().build(income)
        adjusted = AdjustedProfitBuilder().build(self.standard_model, income)

        self.assertEqual(income["summary"]["gross_profit_value"], 180.0)
        self.assertEqual(income["summary"]["operating_profit_value"], 140.0)
        self.assertEqual(income["summary"]["profit_before_financing_and_tax_value"], 147.0)
        self.assertEqual(income["summary"]["profit_before_tax_value"], 144.0)
        self.assertTrue(profit_tab["available"])
        self.assertEqual(profit_tab["lines"][2]["label"], "مجمل الربح")
        self.assertEqual(adjusted["adjusted_profit_value"], 147.0)
        self.assertEqual(adjusted["additions_total_value"], 6.0)
        self.assertEqual(adjusted["deductions_total_value"], 3.0)
        self.assertEqual(adjusted["additions"][0]["label"], "المخصصات المكونة خلال العام")
        self.assertEqual(adjusted["additions"][0]["amount_value"], 6.0)

    def test_zakat_period_metrics_and_equity_builder(self) -> None:
        income = IncomeStatementIFRS18Builder().build(self.engagement, self.standard_model, {})
        balance_sheet = {
            "sections": [
                {
                    "title": "حقوق الملكية",
                    "groups": [
                        {"title": "رأس المال", "lines": [{"label": "رأس المال", "closing_total_value": 100.0}]},
                        {"title": "احتياطي نظامي", "lines": [{"label": "الاحتياطي النظامي", "closing_total_value": 12.0}]},
                        {"title": "أرباح مبقاة", "lines": [{"label": "أرباح (خسائر) مبقاة", "closing_total_value": 187.0}]},
                        {"title": "احتياطي القيمة العادلة", "lines": [{"label": "احتياطي القيمة العادلة", "closing_total_value": 5.0}]},
                    ],
                }
            ],
            "summary": {"equity_total_value": 304.0},
        }
        equity = EquityStatementBuilder().build(self.standard_model, balance_sheet, income)
        adjusted = AdjustedProfitBuilder().build(self.standard_model, income)
        zakat = ZakatBaseBuilder().build(self.engagement, self.standard_model, adjusted, equity)

        self.assertEqual(equity["summary"]["bridge_status"], "متطابق")
        self.assertEqual(zakat["period_start"], "2025-01-01")
        self.assertEqual(zakat["day_count"], 365)
        self.assertEqual(zakat["zakat_rate"], "2.578%")
        self.assertAlmostEqual(zakat["zakat_due_recognized_in_bs_value"], 7.140183615819209, places=9)
        equity_labels = [row["label"] for row in equity["rows"]]
        self.assertNotIn("أثر التغير في السياسات المحاسبية", equity_labels)
        self.assertIn("رصيد نهاية العام", equity_labels)


if __name__ == "__main__":
    unittest.main()
