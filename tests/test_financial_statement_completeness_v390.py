from __future__ import annotations

from datetime import date, datetime
from types import SimpleNamespace

from app.services.statements.disclosures import GeneralDisclosuresBuilder, SupplementaryDisclosuresBuilder
from app.services.statements.notes_builder import NotesBuilder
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


def test_general_and_supplementary_disclosures_build_meaningful_notes():
    standard_model = _sample_standard_model()
    notes_payload = NotesBuilder().build(standard_model, show_comparative=True)
    general = GeneralDisclosuresBuilder().build(_sample_engagement(), standard_model, notes_payload)
    supplementary = SupplementaryDisclosuresBuilder().build(_sample_engagement(), standard_model, {"zakat_due_recognized_in_bs": "4"})

    assert general["summary"]["count"] == 3
    assert general["notes"][0]["title"] == "المعلومات العامة عن المنشأة"
    eos_note = next(note for note in supplementary["notes"] if note["key"] == "end-of-service-benefits")
    assert eos_note["available"] is True
    assert eos_note["rows"][1]["amount_value"] == 5.0
    related_note = next(note for note in supplementary["notes"] if note["key"] == "related-parties")
    assert related_note["available"] is True
    assert related_note["rows"][0]["account_display"] == "جاري شريك"


def test_workspace_builder_exposes_validation_and_cash_flow_reconciliation():
    workspace = StatementsWorkspaceBuilder().build(_sample_engagement(), _sample_standard_model())
    assert workspace["general_disclosures"]["summary"]["count"] == 3
    assert workspace["supplementary_disclosures"]["summary"]["count"] >= 2
    assert "reconciliation_difference" in workspace["cash_flow"]["summary"]
    assert workspace["validation"]["summary"]["issues_count"] >= 0
    assert workspace["completeness"]["validation_status"] in {"passed", "failed", "needs-review"}
    assert workspace["statement_linkage"]["summary"]["total_notes"] >= 1
    assert workspace["statement_linkage"]["summary"]["matched_count"] >= 1
    assert "statement_linkage_ok" in workspace["validation"]["summary"]
    cash_note_link = next(link for link in workspace["statement_linkage"]["financial_position"] if link["note_key"] == "cash-and-cash-equivalents")
    assert cash_note_link["status"] == "matched"
    assert cash_note_link["statement_total_value"] == 150.0
