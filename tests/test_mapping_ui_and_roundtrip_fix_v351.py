from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from openpyxl import Workbook

from app.services.excel.standardized_mapping_excel_service import StandardizedMappingExcelService
from app.ui.file_screen_registry import get_screen_config


class _ExcelHarness:
    def get_account_statement_options(self):
        return ['المركز المالي', 'قائمة الدخل']

    def get_account_main_tab_options(self):
        return ['الأصول', 'الخصوم', 'الإيرادات', 'المصروفات']

    def get_account_sub_tab_map(self):
        return {'الأصول': ['متداولة']}

    def get_account_detail_tab_map(self):
        return {'الأصول||متداولة': ['نقدية']}

    def get_classification_settings_context(self):
        return {'paths': []}


class MappingUiAndRoundtripFixV351Tests(unittest.TestCase):
    def test_mapping_screens_load_standardized_javascript_bundle(self) -> None:
        accounts = get_screen_config('accounts')
        exceptions = get_screen_config('exceptions')
        self.assertIn('/static/js/standardized_chart/linked_dropdowns.js', accounts.js_files)
        self.assertIn('/static/js/standardized_chart/bulk_actions.js', accounts.js_files)
        self.assertIn('/static/js/standardized_chart/validation_panel.js', accounts.js_files)
        self.assertIn('/static/js/files/standardized_mapping.js', accounts.js_files)
        self.assertEqual(accounts.js_files, exceptions.js_files)

    def test_roundtrip_import_accepts_legacy_header_aliases(self) -> None:
        with TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / 'legacy_roundtrip.xlsx'
            wb = Workbook()
            ws = wb.active
            ws.title = 'الميزان المبوب'
            ws.append(['القائمة', 'التصنيف الرئيسي', 'المستوى الثاني', 'المستوى الثالث', 'External ID'])
            ws.append(['المركز المالي', 'الأصول', 'متداولة', 'نقدية', 'TBMAP-1-r1'])
            wb.save(path)

            service = StandardizedMappingExcelService(_ExcelHarness())
            rows = service.import_roundtrip_tabs(path)
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]['statement_tab'], 'المركز المالي')
            self.assertEqual(rows[0]['main_tab'], 'الأصول')
            self.assertEqual(rows[0]['sub_tab'], 'متداولة')
            self.assertEqual(rows[0]['detail_tab'], 'نقدية')


if __name__ == '__main__':
    unittest.main()
