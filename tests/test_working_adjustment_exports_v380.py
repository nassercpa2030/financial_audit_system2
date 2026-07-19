from pathlib import Path
from types import SimpleNamespace

from openpyxl import load_workbook

from app.core.settings import settings
from app.services.working_adjustment_service import (
    LEGACY_SYSTEM_DIFFERENCE_DESCRIPTION,
    WorkingAdjustmentService,
)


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
        id=15,
        client_name="عميل اختبار",
        fiscal_year_label="2025",
        working_adjustments_json=None,
        working_adjustments_counter=0,
        working_adjustments_updated_at=None,
    )


def test_export_sanitization_hides_legacy_sys_diff(monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "UPLOADS_DIR", str(tmp_path))
    service = WorkingAdjustmentService(DummyFileService())
    entry = {
        "entry_id": "ADJ-0001",
        "entry_date": "2026-03-28",
        "status": "approved",
        "entry_type": "difference_settlement",
        "balance_layer": "opening",
        "balance_layer_label": "افتتاحي",
        "title": "قيد فرق قديم",
        "description": "قيد قديم",
        "lines": [
            {
                "line_id": "1",
                "account_code": "SYS-DIFF",
                "account_name": "فروقات ضبط الميزان",
                "description": "سطر قديم",
                "debit": 0.0,
                "credit": 5.0,
                "line_role": "difference",
            },
            {
                "line_id": "2",
                "account_code": "5101",
                "account_name": "مصروفات تشغيلية",
                "description": "حساب إغلاق القيد",
                "debit": 5.0,
                "credit": 0.0,
                "line_role": "closing_account",
            },
        ],
    }

    safe_lines = service._iter_export_lines(entry)
    assert safe_lines[0]["account_code"] == ""
    assert safe_lines[0]["account_name"] == ""
    assert safe_lines[0]["description"] == LEGACY_SYSTEM_DIFFERENCE_DESCRIPTION

    xlsx_path = tmp_path / "entry.xlsx"
    service._build_xlsx(xlsx_path, make_file(), entry)
    workbook = load_workbook(xlsx_path)
    sheet = workbook.active
    values = [cell for row in sheet.iter_rows(values_only=True) for cell in row if cell is not None]
    assert "SYS-DIFF" not in values
    assert "فروقات ضبط الميزان" not in values
    assert LEGACY_SYSTEM_DIFFERENCE_DESCRIPTION in values


def test_pdf_css_uses_cross_platform_font_stack(monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "PROJECT_ROOT", str(tmp_path))
    service = WorkingAdjustmentService(DummyFileService())
    css = service._build_pdf_css()
    assert "/usr/share/fonts" not in css
    assert "Amiri" in css
    assert "Noto Naskh Arabic" in css
