from __future__ import annotations

import json
import unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from openpyxl import load_workbook

from app.core.settings import settings
from app.services.file_service_carry_forward_mixin import FileServiceCarryForwardMixin
from app.services.file_service_trial_balance_ops_mixin import FileServiceTrialBalanceOpsMixin


class _RepoStub:
    def __init__(self, files):
        self._files = files

    def list_by_client_id(self, client_id, organization_id=None):
        return [item for item in self._files if item.client_id == client_id and (organization_id is None or item.organization_id == organization_id)]


class _CarryForwardHarness(FileServiceCarryForwardMixin):
    def __init__(self, files, models):
        self.repository = _RepoStub(files)
        self._models = models

    def get_trial_balance_standardized_model(self, engagement_file, **kwargs):
        return self._models.get(engagement_file.id)

    def _normalize_account_code_lookup(self, value: str) -> str:
        return ''.join(ch for ch in str(value or '') if ch.isdigit())

    def _normalize_account_lookup_name(self, value: str) -> str:
        return ' '.join(str(value or '').split()).lower()


class _ExportHarness(FileServiceTrialBalanceOpsMixin):
    def __init__(self, standard_model):
        self._standard_model = standard_model
        self.repository = SimpleNamespace(save=lambda x: x)

    def get_trial_balance_standardized_model(self, engagement_file, **kwargs):
        return self._standard_model




class _SaveRepoStub:
    def save(self, engagement_file):
        return engagement_file


class _SaveTabsHarness(FileServiceTrialBalanceOpsMixin):
    def __init__(self):
        self.repository = _SaveRepoStub()
        self.saved_excel_called = False

    def _update_current_version_from_file(self, engagement_file):
        return None

    def materialize_standardized_trial_balance(self, engagement_file):
        return None

    def save_standardized_model_excel_artifact(self, engagement_file):
        self.saved_excel_called = True
        return None

    def _learn_from_tab_updates(self, engagement_file, changed_row_uids, previous_tabs_with_meta):
        return None

    def resolve_or_create_classification_path(self, **kwargs):
        return 77

    def get_account_main_tab_map(self):
        return {
            'المركز المالي': ['الأصول', 'الخصوم', 'حقوق الملكية'],
            'قائمة الدخل': ['الإيرادات', 'المصروفات'],
            'خارج القوائم': ['حسابات خارجية'],
            'غير مبوب': ['غير مبوب'],
        }

    def get_account_sub_tab_map(self):
        return {
            'الأصول': ['متداولة'],
            'الإيرادات': ['تشغيلية'],
            'المصروفات': ['تكلفة المبيعات'],
            'غير مبوب': ['غير محدد'],
        }

    def get_account_detail_tab_map(self):
        return {
            'الأصول||متداولة': ['نقدية'],
            'الإيرادات||تشغيلية': ['مبيعات'],
            'المصروفات||تكلفة المبيعات': ['تكلفة مباشرة'],
            'غير مبوب||غير محدد': ['غير محدد'],
        }

    def _infer_statement_from_main_tab(self, main_tab: str) -> str:
        mapping = {
            'الأصول': 'المركز المالي',
            'الخصوم': 'المركز المالي',
            'حقوق الملكية': 'المركز المالي',
            'الإيرادات': 'قائمة الدخل',
            'المصروفات': 'قائمة الدخل',
            'حسابات خارجية': 'خارج القوائم',
        }
        return mapping.get(main_tab, 'غير مبوب')

    def _build_detail_key(self, main_tab: str, sub_tab: str) -> str:
        return f'{main_tab}||{sub_tab}'


class MappingWorkflowBundleV310Tests(unittest.TestCase):
    def test_opening_comparison_uses_previous_closed_file(self) -> None:
        previous_file = SimpleNamespace(id=1, client_id=7, organization_id=1, file_status='closed', period_end=date(2024, 12, 31), fiscal_year_label='2024')
        current_file = SimpleNamespace(id=2, client_id=7, organization_id=1, file_status='in_progress', period_end=date(2025, 12, 31), fiscal_year_label='2025')
        harness = _CarryForwardHarness(
            [previous_file, current_file],
            {
                1: {"available": True, "rows": [{"account_code": '101', "account_name": 'النقدية', "closing_debit": 100.0, "closing_credit": 0.0}]},
                2: {"available": True, "rows": [{"account_code": '101', "account_name": 'النقدية', "opening_debit": 100.0, "opening_credit": 0.0}]},
            },
        )
        payload = harness.get_opening_balance_comparison(current_file)
        self.assertTrue(payload['available'])
        self.assertEqual(payload['summary']['difference_count'], 0)
        self.assertEqual(payload['rows'][0]['status_label'], 'مطابق')

    def test_standardized_model_excel_export_contains_required_headers(self) -> None:
        standard_model = {
            "available": True,
            "rows": [
                {
                    "account_code": '1001',
                    "account_name": 'النقدية',
                    "account_display": '1001 - النقدية',
                    "opening_debit": 10.2,
                    "opening_credit": 0.0,
                    "period_debit": 5.0,
                    "period_credit": 1.0,
                    "closing_debit": 14.2,
                    "closing_credit": 0.0,
                    "statement_tab": 'المركز المالي',
                    "main_tab": 'الأصول',
                    "sub_tab": 'متداولة',
                    "detail_tab": 'نقدية',
                }
            ]
        }
        harness = _ExportHarness(standard_model)
        file_stub = SimpleNamespace(id=5, trial_balance_standardized_excel_name='')
        path = harness.save_standardized_model_excel_artifact(file_stub)
        file_stub.trial_balance_standardized_excel_name = str(Path(path).relative_to(Path(settings.UPLOADS_DIR))) if Path(path).is_absolute() else str(path)
        path = harness.export_standardized_model_excel(file_stub)
        self.assertTrue(Path(path).exists())
        workbook = load_workbook(path)
        sheet = workbook.active
        headers = [cell.value for cell in sheet[1]]
        self.assertEqual(headers[:4], ['مسلسل', 'رقم الحساب', 'اسم الحساب', 'مدين افتتاحي'])
        self.assertEqual(sheet['B2'].value, '1001')
        self.assertEqual(sheet['C2'].value, 'النقدية')

    def test_save_trial_balance_account_tabs_marks_manual_and_keeps_path_id(self) -> None:
        harness = _SaveTabsHarness()
        file_stub = SimpleNamespace(id=9, trial_balance_account_tabs_json=None)
        saved = harness.save_trial_balance_account_tabs(
            engagement_file=file_stub,
            account_tabs={
                'r1': {
                    'statement_tab': 'المركز المالي',
                    'main_tab': 'الأصول',
                    'sub_tab': 'متداولة',
                    'detail_tab': 'نقدية',
                }
            },
        )
        payload = json.loads(saved.trial_balance_account_tabs_json)
        self.assertEqual(payload['r1']['classification_origin'], 'manual')
        self.assertEqual(payload['r1']['classification_origin_label'], 'تعديل يدوي')
        self.assertEqual(payload['r1']['classification_path_id'], '77')
        self.assertTrue(harness.saved_excel_called)


if __name__ == '__main__':
    unittest.main()
