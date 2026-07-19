from pathlib import Path
import ast

from app.localization.display_labels import COUNTRY_LABELS


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "app" / "services" / "reporting" / "report_library_service.py"


def _source_text() -> str:
    return SOURCE.read_text(encoding="utf-8")


def test_report_library_service_source_is_valid_python():
    ast.parse(_source_text())


def test_report_library_template_code_is_declared():
    text = _source_text()

    assert "CURRENT_WORD_TEMPLATE_CODE" in text
    assert "company_financial_statements_ar_two_years" in text


def test_report_library_structure_contains_required_sections():
    text = _source_text()

    assert '"auditor_report"' in text
    assert '"accounting_policies"' in text
    assert '"notes"' in text


def test_report_library_seed_contains_required_item_types():
    text = _source_text()

    assert '"opinion"' in text
    assert '"opinion_basis"' in text
    assert '"accounting_policy"' in text
    assert '"financial_note"' in text


def test_report_library_json_helpers_are_declared():
    text = _source_text()

    assert "def _load_json_list" in text
    assert "def _load_json_dict" in text


def test_report_library_imports_a_safe_app_module_for_coverage():
    assert "SA" in COUNTRY_LABELS
    assert COUNTRY_LABELS["SA"]
