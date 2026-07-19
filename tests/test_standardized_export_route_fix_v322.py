from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from fastapi.testclient import TestClient

import main
from app.api import files_runtime
from app.services.file_service_trial_balance_ops_mixin import FileServiceTrialBalanceOpsMixin


class _ServiceHarness(FileServiceTrialBalanceOpsMixin):
    def __init__(self, export_path: Path | None):
        self.repository = SimpleNamespace(session=SimpleNamespace(close=lambda: None), save=lambda x: x)
        self._export_path = export_path

    def get_file(self, file_id: int):
        return SimpleNamespace(
            id=file_id,
            client_name='عميل',
            fiscal_year_label='2025',
            trial_balance_standardized_excel_name=str(self._export_path.name) if self._export_path else '',
            trial_balance_original_name='tb.xlsx',
            trial_balance_selected_sheet='ورقة1',
            trial_balance_header_row_index=4,
            client_id=1,
            period_end=None,
            file_status='in_progress',
            country_code='SA',
            reporting_framework='SOCPA_IFRS',
            tax_profile='zakat',
            retained_earnings_method='after_zakat_direct',
            report_language='ar',
            system_language='ar',
            progress_percent=0,
        )

    def can_view_file(self, current_user, engagement_file):
        return True

    def export_standardized_model_excel(self, engagement_file):
        if self._export_path is None:
            raise ValueError('لا يوجد ملف Excel مبوب محفوظ لهذا الملف حتى الآن. احفظ التبويب أولاً ثم أعد المحاولة.')
        return self._export_path

    # methods used when rendering detail page on missing file
    def get_statements_workspace(self, engagement_file):
        return {'available': False}

    def get_partner_entries(self, engagement_file):
        return []

    def get_opening_balance_comparison(self, engagement_file):
        return {'available': False, 'rows': [], 'summary': {}}

    def get_classification_settings_context(self):
        return {'available': True}

    def list_trial_balance_versions(self, file_id):
        return []

    def get_current_version_carry_forward_summary(self, engagement_file):
        return {}

    def get_classification_memory_summary(self, engagement_file):
        return {}

    def get_archive_summary(self, engagement_file):
        return {}

    def get_trial_balance_preview(self, engagement_file, selected_sheet_name=None, header_row_number=None):
        return {'standardized_preview': {'standard_model': {'available': False}}}

    odt_export_service = SimpleNamespace(build_reports_context=lambda ef, ws: {})


class _OverviewShouldNotHandle:
    @property
    def repository(self):
        return SimpleNamespace(session=object())

    def __getattr__(self, name):
        raise AssertionError('Overview mapping route should not handle export-standardized-excel requests')


class StandardizedExportRouteFixV322Tests(unittest.TestCase):
    def test_export_route_returns_saved_xlsx(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            export_path = Path(tmpdir) / 'saved.xlsx'
            export_path.write_bytes(b'PK\x03\x04xlsx')
            service = _ServiceHarness(export_path)
            client = TestClient(main.app)
            with patch.object(files_runtime, 'get_file_service', return_value=service), \
                 patch.object(files_runtime, 'resolve_current_user', return_value=(None, None)):
                response = client.get('/files/1/mapping/export-standardized-excel')
            self.assertEqual(response.status_code, 200)
            self.assertIn('application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', response.headers.get('content-type', ''))
            self.assertIn('.xlsx', response.headers.get('content-disposition', ''))
            self.assertTrue(response.content.startswith(b'PK\x03\x04'))

    def test_export_route_shows_page_error_when_no_saved_file_exists(self):
        service = _ServiceHarness(None)
        client = TestClient(app=main.app)
        with patch.object(files_runtime, 'get_file_service', return_value=service), \
             patch.object(files_runtime, 'resolve_current_user', return_value=(None, None)):
            response = client.get('/files/1/mapping/export-standardized-excel')
        self.assertEqual(response.status_code, 400)
        self.assertIn('لا يوجد ملف Excel مبوب محفوظ لهذا الملف حتى الآن', response.text)


if __name__ == '__main__':
    unittest.main()
