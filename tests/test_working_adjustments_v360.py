from pathlib import Path
from types import SimpleNamespace

from app.core.settings import settings
from app.services.working_adjustment_service import WorkingAdjustmentService


class DummyRepository:
    def save(self, file_obj):
        return file_obj


class DummyFileService:
    def __init__(self):
        self.repository = DummyRepository()


class DummyFile(SimpleNamespace):
    pass


def make_file():
    return DummyFile(
        id=11,
        client_name="عميل اختبار",
        fiscal_year_label="2025",
        working_adjustments_json=None,
        working_adjustments_counter=0,
        working_adjustments_updated_at=None,
    )


def test_difference_entries_can_be_created_for_opening_and_period(monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "UPLOADS_DIR", str(tmp_path))
    service = WorkingAdjustmentService(DummyFileService())
    engagement_file = make_file()
    standard_model = {
        "available": True,
        "phase_balances": {
            "opening": {
                "difference_value": 5.0,
                "difference": "5",
                "status": "debit_larger",
                "larger_side_label": "المدين أكبر",
                "debit_total": "105",
                "credit_total": "100",
            },
            "period": {
                "difference_value": 3.0,
                "difference": "3",
                "status": "credit_larger",
                "larger_side_label": "الدائن أكبر",
                "debit_total": "50",
                "credit_total": "53",
            },
        },
        "balance_validation": {
            "invalid_rows": [
                {"account_code": "1101", "account_name": "البنك", "account_display": "1101 - البنك", "opening_net": 50.0, "period_net": 0.0, "difference_value": 5.0},
                {"account_code": "5101", "account_name": "مصروفات تشغيلية", "account_display": "5101 - مصروفات تشغيلية", "opening_net": 0.0, "period_net": -12.0, "difference_value": 3.0},
            ],
        },
        "rows": [
            {"account_code": "5101", "account_name": "مصروفات تشغيلية"},
            {"account_code": "1101", "account_name": "البنك"},
        ],
    }

    entries = service.ensure_difference_entries(engagement_file, standard_model)
    assert len(entries) == 2
    opening_entry = next(entry for entry in entries if entry["balance_layer"] == "opening")
    movement_entry = next(entry for entry in entries if entry["balance_layer"] == "movement")
    assert opening_entry["status"] == "draft"
    assert movement_entry["status"] == "draft"
    assert opening_entry["lines"][0]["account_code"] == "1101"
    assert opening_entry["lines"][0]["credit"] == 5.0
    assert movement_entry["difference_summary"]["phase_key"] == "period"

    approved = service.approve_difference_entry(
        engagement_file,
        entry_id=opening_entry["entry_id"],
        closing_account_code="5101",
        closing_account_name="مصروفات تشغيلية",
        entry_description="قيد تسوية افتتاحي",
    )
    assert approved["status"] == "approved"
    assert approved["pdf_relative_path"]
    assert approved["xlsx_relative_path"]
    assert (tmp_path / approved["pdf_relative_path"]).exists()
    assert (tmp_path / approved["xlsx_relative_path"]).exists()


def test_manual_opening_and_movement_entries_update_separate_columns(monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "UPLOADS_DIR", str(tmp_path))
    service = WorkingAdjustmentService(DummyFileService())
    engagement_file = make_file()

    service.create_manual_entry(
        engagement_file,
        balance_layer="opening",
        source_account_code="1101",
        source_account_name="البنك",
        target_account_code="1201",
        target_account_name="الأصول الثابتة",
        amount=7,
        description="إعادة تبويب افتتاحي",
    )
    service.create_manual_entry(
        engagement_file,
        balance_layer="movement",
        source_account_code="1101",
        source_account_name="البنك",
        target_account_code="5101",
        target_account_name="مصروفات تشغيلية",
        amount=3,
        description="إعادة تبويب حركة",
    )

    source_items = [
        {
            "row_uid": "r1",
            "source_row_number": 1,
            "account_display": "1101 - البنك",
            "account_code": "1101",
            "account_name": "البنك",
            "opening_debit": 10.0,
            "opening_credit": 0.0,
            "period_debit": 2.0,
            "period_credit": 1.0,
            "closing_debit": 11.0,
            "closing_credit": 0.0,
            "closing_balance": 11.0,
        }
    ]
    adjusted = service.apply_impacts_to_source_items(engagement_file, source_items)
    bank = next(item for item in adjusted if item["account_code"] == "1101")
    assert bank["opening_credit"] == 7.0
    assert bank["period_credit"] == 4.0
    assert bank["closing_balance"] == 1.0

    fixed_asset = next(item for item in adjusted if item["account_code"] == "1201")
    assert fixed_asset["opening_debit"] == 7.0
    expense = next(item for item in adjusted if item["account_code"] == "5101")
    assert expense["period_debit"] == 3.0
