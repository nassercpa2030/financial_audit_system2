from types import SimpleNamespace

from app.services.statements.fixed_assets_note_builder import FixedAssetsNoteBuilder
from app.services.statements.notes_builder import NotesBuilder
from app.services.statements.zakat.base_builder import ZakatBaseBuilder


def test_cash_note_groups_banks_by_detail_tab_even_without_bank_keyword():
    builder = NotesBuilder()
    standard_model = {
        "available": True,
        "rows": [
            {
                "row_uid": "1",
                "statement_tab": "المركز المالي",
                "main_tab": "الأصول",
                "sub_tab": "متداولة",
                "detail_tab": "بنوك",
                "account_name": "مصرف الإنماء",
                "account_display": "12011001 - مصرف الإنماء",
                "opening_debit": 0,
                "opening_credit": 0,
                "closing_debit": 100,
                "closing_credit": 0,
            }
        ],
    }
    notes = builder.build(standard_model)
    cash_note = next(item for item in notes["financial_position"] if item["key"] == "cash-and-cash-equivalents")
    banks_group = next(group for group in cash_note["groups"] if group["title"] == "البنوك")
    assert banks_group["has_rows"] is True
    assert banks_group["detail_lines"][0]["account_display"].startswith("12011001")


def test_zakat_base_uses_closing_non_current_assets_not_opening():
    builder = ZakatBaseBuilder()
    engagement_file = SimpleNamespace(period_end=None, zakat_period_mode="normal", zakat_period_start_override=None)
    standard_model = {
        "available": True,
        "rows": [
            {
                "statement_tab": "المركز المالي",
                "main_tab": "الأصول",
                "sub_tab": "غير متداولة",
                "detail_tab": "أصول ثابتة",
                "account_name": "أصل ثابت",
                "account_display": "أصل ثابت",
                "opening_balance": 1000,
                "opening_side": "مدين",
                "closing_balance": 700,
                "closing_side": "مدين",
                "opening_debit": 1000,
                "opening_credit": 0,
                "closing_debit": 700,
                "closing_credit": 0,
            }
        ],
    }
    adjusted_profit = {"adjusted_profit_value": 0}
    equity_statement = {}
    payload = builder.build(engagement_file, standard_model, adjusted_profit, equity_statement)
    deduction = next(item for item in payload["deductions"] if item["label"] == "صافي الأصول غير المتداولة")
    assert deduction["amount_value"] == 700
    assert payload["non_current_assets_source"] == "closing_financial_position"


def test_zakat_base_deducts_accumulated_depreciation_from_non_current_assets():
    builder = ZakatBaseBuilder()
    engagement_file = SimpleNamespace(period_end=None, zakat_period_mode="normal", zakat_period_start_override=None)
    standard_model = {
        "available": True,
        "rows": [
            {
                "statement_tab": "المركز المالي",
                "main_tab": "الأصول",
                "sub_tab": "غير متداولة",
                "detail_tab": "أصول ثابتة",
                "account_name": "معدات",
                "account_display": "معدات",
                "opening_balance": 1000,
                "opening_side": "مدين",
                "closing_balance": 1000,
                "closing_side": "مدين",
                "opening_debit": 1000,
                "opening_credit": 0,
                "closing_debit": 1000,
                "closing_credit": 0,
            },
            {
                "statement_tab": "المركز المالي",
                "main_tab": "الأصول",
                "sub_tab": "غير متداولة",
                "detail_tab": "مجمع إهلاك",
                "account_name": "مجمع إهلاك معدات",
                "account_display": "مجمع إهلاك معدات",
                "opening_balance": 200,
                "opening_side": "دائن",
                "closing_balance": 300,
                "closing_side": "دائن",
                "opening_debit": 0,
                "opening_credit": 200,
                "closing_debit": 0,
                "closing_credit": 300,
            },
        ],
    }
    payload = builder.build(engagement_file, standard_model, {"adjusted_profit_value": 0}, {})
    deduction = next(item for item in payload["deductions"] if item["label"] == "صافي الأصول غير المتداولة")
    assert deduction["amount_value"] == 700


def test_zakat_base_uses_closing_fair_value_reserve_for_exclusion():
    builder = ZakatBaseBuilder()
    engagement_file = SimpleNamespace(period_end=None, zakat_period_mode="normal", zakat_period_start_override=None)
    standard_model = {
        "available": True,
        "rows": [
            {
                "statement_tab": "المركز المالي",
                "main_tab": "حقوق الملكية",
                "sub_tab": "احتياطي قيمة عادلة",
                "detail_tab": "احتياطي القيمة العادلة",
                "account_name": "احتياطي القيمة العادلة",
                "account_display": "احتياطي القيمة العادلة",
                "opening_balance": 0,
                "opening_side": "دائن",
                "closing_balance": 5,
                "closing_side": "دائن",
                "opening_debit": 0,
                "opening_credit": 0,
                "closing_debit": 0,
                "closing_credit": 5,
            }
        ],
    }
    payload = builder.build(engagement_file, standard_model, {"adjusted_profit_value": 0}, {})
    deduction = next(item for item in payload["deductions"] if item["label"] == "احتياطي القيمة العادلة المستبعد")
    assert deduction["amount_value"] == 5


def test_fixed_assets_note_uses_accumulated_depreciation_rows():
    builder = FixedAssetsNoteBuilder()
    standard_model = {
        "available": True,
        "rows": [
            {
                "statement_tab": "المركز المالي",
                "main_tab": "الأصول",
                "sub_tab": "غير متداولة",
                "detail_tab": "أصول ثابتة",
                "account_name": "معدات",
                "account_display": "معدات",
                "opening_debit": 1000,
                "opening_credit": 0,
                "closing_debit": 1200,
                "closing_credit": 0,
            },
            {
                "statement_tab": "المركز المالي",
                "main_tab": "الأصول",
                "sub_tab": "غير متداولة",
                "detail_tab": "مجمع إهلاك",
                "account_name": "مجمع إهلاك معدات",
                "account_display": "مجمع إهلاك معدات",
                "opening_debit": 0,
                "opening_credit": 100,
                "closing_debit": 0,
                "closing_credit": 160,
            },
        ],
    }
    payload = builder.build(standard_model, {"available": True})
    assert payload["rows"][0]["depreciation_opening"] == "100"
    assert payload["rows"][0]["depreciation_closing"] == "160"
    assert payload["rows"][0]["net_book_closing"] == "1,040"
