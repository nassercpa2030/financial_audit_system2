from __future__ import annotations

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from openpyxl import Workbook, load_workbook

from app.services.excel.standardized_mapping_excel_service import StandardizedMappingExcelService
from app.services.file_service_classification_metadata_mixin import FileServiceClassificationMetadataMixin
from app.services.tb_parser_service import TBParserService


class _CanonicalHarness(FileServiceClassificationMetadataMixin):
    def get_account_statement_options(self):
        return ['غير مبوب', 'المركز المالي', 'قائمة الدخل', 'خارج القوائم']

    def get_account_main_tab_options(self):
        return ['غير مبوب', 'الأصول', 'الخصوم', 'حقوق الملكية', 'الإيرادات', 'المصروفات', 'حسابات خارجية']

    def get_account_sub_tab_map(self):
        return {
            'الأصول': ['غير محدد', 'متداولة', 'غير متداولة'],
            'المصروفات': ['غير محدد', 'تكلفة المبيعات'],
            'غير مبوب': ['غير محدد'],
        }

    def get_account_detail_tab_map(self):
        return {
            'الأصول||متداولة': ['غير محدد', 'نقدية', 'بنوك'],
            'المصروفات||تكلفة المبيعات': ['غير محدد', 'تكلفة مباشرة'],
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


class _SettingsHarness(_CanonicalHarness):
    def __init__(self, paths):
        self._paths = paths

    def _list_all_classification_paths(self):
        return list(self._paths)

    def _list_active_classification_paths(self):
        return [item for item in self._paths if item.is_active]


class _ExcelHarness:
    def get_account_statement_options(self):
        return ['المركز المالي', 'قائمة الدخل']

    def get_account_main_tab_options(self):
        return ['الأصول', 'الخصوم', 'الإيرادات', 'المصروفات']

    def get_account_sub_tab_map(self):
        return {
            'الأصول': ['متداولة'],
            'الإيرادات': ['إيرادات تشغيلية'],
        }

    def get_account_detail_tab_map(self):
        return {
            'الأصول||متداولة': ['نقدية'],
            'الإيرادات||إيرادات تشغيلية': ['مبيعات'],
        }

    def get_classification_settings_context(self):
        return {
            'paths': [
                {
                    'statement_name': 'المركز المالي',
                    'main_tab': 'الأصول',
                    'sub_tab': 'متداولة',
                    'detail_tab': 'نقدية',
                    'is_active': True,
                },
                {
                    'statement_name': 'قائمة الدخل',
                    'main_tab': 'الإيرادات',
                    'sub_tab': 'إيرادات تشغيلية',
                    'detail_tab': 'مبيعات',
                    'is_active': True,
                },
            ]
        }


class TBParserImportBundleV323Tests(unittest.TestCase):
    def test_parser_reads_classification_columns_from_saved_mapping_when_headers_are_custom(self) -> None:
        with TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / 'custom_mapped_tb.xlsx'
            wb = Workbook()
            ws = wb.active
            ws.append(['acct', 'stmt_custom', 'main_custom', 'sub_custom', 'detail_custom'])
            ws.append(['1001', 'Statement of Financial Position', 'Assets', 'Current', 'Cash'])
            wb.save(path)
            wb.close()  # Ensure workbook is properly closed

            parser = TBParserService(
                standardized_model_builder=lambda **kwargs: {'available': False, 'rows': [], 'preview_rows': [], 'excluded_rows': [], 'categorized_results': [], 'column_options': []},
                load_mapping=lambda raw: json.loads(raw) if raw else {},
                load_account_tabs=lambda raw: {},
                get_mapping_fields=lambda: [],
            )
            engagement_file = SimpleNamespace(
                trial_balance_selected_sheet=None,
                trial_balance_header_row_index=0,
                trial_balance_mapping_json=json.dumps({
                    'statement_tab': '1',
                    'main_tab': '2',
                    'sub_tab': '3',
                    'detail_tab': '4',
                }, ensure_ascii=False),
            )
            imported = parser.extract_uploaded_account_tabs(engagement_file=engagement_file, file_path=path)
            self.assertEqual(len(imported), 1)
            self.assertEqual(imported[0]['statement_tab'], 'Statement of Financial Position')
            self.assertEqual(imported[0]['main_tab'], 'Assets')
            self.assertEqual(imported[0]['sub_tab'], 'Current')
            self.assertEqual(imported[0]['detail_tab'], 'Cash')


class ClassificationNormalizationBundleV323Tests(unittest.TestCase):
    def test_canonicalize_imported_payload_maps_english_values_to_system_labels(self) -> None:
        harness = _CanonicalHarness()
        payload = harness.canonicalize_imported_classification_payload(
            statement_tab='Statement of Financial Position',
            main_tab='Assets',
            sub_tab='Current',
            detail_tab='Cash',
        )
        self.assertEqual(payload['statement_tab'], 'المركز المالي')
        self.assertEqual(payload['main_tab'], 'الأصول')
        self.assertEqual(payload['sub_tab'], 'متداولة')
        self.assertEqual(payload['detail_tab'], 'نقدية')

    def test_settings_context_keeps_inactive_paths_visible(self) -> None:
        paths = [
            SimpleNamespace(id=1, public_code='DEF-1', statement_name='المركز المالي', main_tab='الأصول', sub_tab='متداولة', detail_tab='نقدية', sort_order=1, is_active=True),
            SimpleNamespace(id=2, public_code='DEF-2', statement_name='المركز المالي', main_tab='الأصول', sub_tab='متداولة', detail_tab='بنوك', sort_order=2, is_active=False),
        ]
        harness = _SettingsHarness(paths)
        context = harness.get_classification_settings_context()
        self.assertEqual(context['summary']['all_count'], 2)
        self.assertEqual(context['summary']['active_count'], 1)
        self.assertEqual(context['summary']['inactive_count'], 1)
        self.assertEqual(len(context['paths']), 2)
        self.assertEqual(context['paths'][1]['detail_tab'], 'بنوك')
        self.assertFalse(context['paths'][1]['is_active'])


class StandardizedExcelMapBundleV323Tests(unittest.TestCase):
    def test_dropdown_map_sheet_contains_hierarchy_columns(self) -> None:
        with TemporaryDirectory() as tmpdir:
            service = StandardizedMappingExcelService(_ExcelHarness())
            output_path = Path(tmpdir) / 'mapped.xlsx'
            standard_model = {
                'rows': [
                    {
                        'row_uid': 'r1',
                        'account_code': '1001',
                        'account_name': 'النقدية',
                        'account_display': '1001 - النقدية',
                        'opening_debit': 0,
                        'opening_credit': 0,
                        'period_debit': 0,
                        'period_credit': 0,
                        'closing_debit': 100,
                        'closing_credit': 0,
                        'statement_tab': 'المركز المالي',
                        'main_tab': 'الأصول',
                        'sub_tab': 'متداولة',
                        'detail_tab': 'نقدية',
                    }
                ]
            }
            engagement_file = SimpleNamespace(id=1)
            service.build_and_save_workbook(engagement_file=engagement_file, standard_model=standard_model, output_path=output_path)
            # Ensure file is properly closed before reading
            workbook = load_workbook(output_path, read_only=False)
            map_sheet = workbook['خريطة القوائم المنسدلة']
            headers = [cell.value for cell in map_sheet[1][:10]]
            self.assertEqual(headers[:6], ['قائمة', 'رئيسي', 'ثانٍ', 'ثالث', 'المفتاح الهرمي', 'الحالة'])
            self.assertEqual(map_sheet['A2'].value, 'المركز المالي')
            self.assertEqual(map_sheet['E2'].value, 'الأصول||متداولة')
            self.assertEqual(map_sheet['G2'].value, 'المركز المالي')


if __name__ == '__main__':
    unittest.main()
