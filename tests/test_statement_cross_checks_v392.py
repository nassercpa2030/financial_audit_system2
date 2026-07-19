from __future__ import annotations

from datetime import date, datetime
from types import SimpleNamespace

from app.services.statements.workspace_builder import StatementsWorkspaceBuilder


def _sample_engagement(**overrides):
    data = {
        "client_name": "شركة الاختبار للمقاولات",
        "period_end": date(2025, 12, 31),
        "fiscal_year_label": "31/12/2025",
        "reporting_framework": "SOCPA_IFRS",
        "tax_profile": "zakat",
        "country_code": "SA",
        "show_comparative_columns": True,
        "reviewer_name": "مراجع الاختبار",
        "audit_manager_name": "مدير الاختبار",
        "retained_earnings_method": "after_zakat_direct",
        "zakat_period_mode": "normal",
        "zakat_period_start_override": None,
        "updated_at": datetime(2026, 4, 2, 10, 30),
    }
    data.update(overrides)
    return SimpleNamespace(**data)


def _sample_standard_model():
    return {
        "available": True,
        "rows": [
            {"statement_tab": "المركز المالي", "main_tab": "الأصول", "sub_tab": "متداولة", "detail_tab": "بنوك", "account_name": "بنك البلاد", "account_display": "بنك البلاد", "opening_balance": 120, "opening_side": "مدين", "closing_balance": 150, "closing_side": "مدين"},
            {"statement_tab": "المركز المالي", "main_tab": "الأصول", "sub_tab": "متداولة", "detail_tab": "عملاء", "account_name": "عملاء محليون", "account_display": "عملاء محليون", "opening_balance": 70, "opening_side": "مدين", "closing_balance": 90, "closing_side": "مدين"},
            {"statement_tab": "المركز المالي", "main_tab": "الأصول", "sub_tab": "غير متداولة", "detail_tab": "أصول ثابتة", "account_name": "معدات", "account_display": "معدات", "opening_balance": 300, "opening_side": "مدين", "closing_balance": 260, "closing_side": "مدين", "opening_debit": 300, "opening_credit": 0, "closing_debit": 260, "closing_credit": 0},
            {"statement_tab": "المركز المالي", "main_tab": "الأصول", "sub_tab": "غير متداولة", "detail_tab": "مجمع إهلاك", "account_name": "مجمع إهلاك معدات", "account_display": "مجمع إهلاك معدات", "opening_balance": 80, "opening_side": "دائن", "closing_balance": 110, "closing_side": "دائن", "opening_debit": 0, "opening_credit": 80, "closing_debit": 0, "closing_credit": 110},
            {"statement_tab": "المركز المالي", "main_tab": "الخصوم", "sub_tab": "متداولة", "detail_tab": "موردون", "account_name": "موردون", "account_display": "موردون", "opening_balance": 60, "opening_side": "دائن", "closing_balance": 75, "closing_side": "دائن"},
            {"statement_tab": "المركز المالي", "main_tab": "الخصوم", "sub_tab": "غير متداولة", "detail_tab": "قرض طويل الأجل", "account_name": "قرض طويل الأجل", "account_display": "قرض طويل الأجل", "opening_balance": 100, "opening_side": "دائن", "closing_balance": 85, "closing_side": "دائن"},
            {"statement_tab": "المركز المالي", "main_tab": "الخصوم", "sub_tab": "غير متداولة", "detail_tab": "مخصص مكافأة نهاية الخدمة", "account_name": "مخصص نهاية الخدمة", "account_display": "مخصص نهاية الخدمة", "opening_balance": 20, "opening_side": "دائن", "closing_balance": 25, "closing_side": "دائن"},
            {"statement_tab": "المركز المالي", "main_tab": "الأصول", "sub_tab": "متداولة", "detail_tab": "أطراف ذات علاقة مدينة", "account_name": "جاري شريك", "account_display": "جاري شريك", "opening_balance": 10, "opening_side": "مدين", "closing_balance": 12, "closing_side": "مدين"},
            {"statement_tab": "المركز المالي", "main_tab": "حقوق الملكية", "sub_tab": "رأس المال", "detail_tab": "رأس المال", "account_name": "رأس المال", "account_display": "رأس المال", "opening_balance": 250, "opening_side": "دائن", "closing_balance": 250, "closing_side": "دائن"},
            {"statement_tab": "المركز المالي", "main_tab": "حقوق الملكية", "sub_tab": "أرباح مبقاة", "detail_tab": "أرباح مبقاة", "account_name": "أرباح مبقاة", "account_display": "أرباح مبقاة", "opening_balance": 50, "opening_side": "دائن", "closing_balance": 80, "closing_side": "دائن"},
            {"statement_tab": "قائمة الدخل", "main_tab": "الإيرادات", "sub_tab": "إيرادات تشغيلية", "detail_tab": "إيرادات خدمات", "account_name": "إيرادات خدمات", "account_display": "إيرادات خدمات", "opening_balance": 200, "opening_side": "دائن", "closing_balance": 320, "closing_side": "دائن"},
            {"statement_tab": "قائمة الدخل", "main_tab": "المصروفات", "sub_tab": "تكلفة المبيعات", "detail_tab": "تكلفة خدمات", "account_name": "تكلفة خدمات", "account_display": "تكلفة خدمات", "opening_balance": 140, "opening_side": "مدين", "closing_balance": 190, "closing_side": "مدين"},
            {"statement_tab": "قائمة الدخل", "main_tab": "المصروفات", "sub_tab": "مصروفات إدارية وعمومية", "detail_tab": "رواتب إدارية", "account_name": "رواتب إدارية", "account_display": "رواتب إدارية", "opening_balance": 20, "opening_side": "مدين", "closing_balance": 25, "closing_side": "مدين"},
            {"statement_tab": "قائمة الدخل", "main_tab": "المصروفات", "sub_tab": "مصروفات إدارية وعمومية", "detail_tab": "استهلاك", "account_name": "استهلاك", "account_display": "استهلاك", "opening_debit": 10, "opening_credit": 0, "closing_debit": 15, "closing_credit": 0, "opening_balance": 10, "opening_side": "مدين", "closing_balance": 15, "closing_side": "مدين"},
            {"statement_tab": "المركز المالي", "main_tab": "الخصوم", "sub_tab": "متداولة", "detail_tab": "زكاة وضريبة", "account_name": "مخصص الزكاة", "account_display": "مخصص الزكاة", "opening_balance": 3, "opening_side": "دائن", "closing_balance": 4, "closing_side": "دائن"},
        ]
    }


def test_workspace_builder_exposes_cross_checks_summary_and_items():
    workspace = StatementsWorkspaceBuilder().build(_sample_engagement(), _sample_standard_model())

    assert workspace["cross_checks"]["summary"]["total_checks"] >= 5
    assert workspace["validation"]["summary"]["cross_checks_total"] == workspace["cross_checks"]["summary"]["total_checks"]
    codes = {item["code"] for item in workspace["cross_checks"]["checks"]}
    assert "income-to-equity" in codes
    assert "zakat-to-balance-sheet" in codes
    assert "cash-balance-افتتاحي" in codes
    assert "cash-balance-ختامي" in codes


def test_cross_checks_detect_intentional_zakat_balance_break():
    broken = _sample_standard_model()
    for row in broken["rows"]:
        if row.get("statement_tab") == "المركز المالي" and row.get("account_display") == "مخصص الزكاة":
            row["closing_balance"] = 20
            row["closing_side"] = "دائن"
            break

    workspace = StatementsWorkspaceBuilder().build(_sample_engagement(), broken)
    zakat_check = next(item for item in workspace["cross_checks"]["checks"] if item["code"] == "zakat-to-balance-sheet")
    assert zakat_check["status"] == "failed"
    assert workspace["validation"]["summary"]["cross_checks_total"] >= 5
