from __future__ import annotations

from datetime import date
import re

from app.models.engagement_file import EngagementFile
from app.models.trial_balance_version import TrialBalanceVersion


class CarryForwardSnapshotMixin:
    def _build_version_standardized_snapshot(self, version: TrialBalanceVersion) -> dict[str, dict[str, dict[str, str]]]:
        if not version.stored_filename or not version.mapping_json:
            return {}
        temp_file = EngagementFile(
            id=version.file_id,
            client_name='',
            period_end=date.today(),
            fiscal_year_label='',
            report_language='ar',
            system_language='ar',
        )
        temp_file.trial_balance_original_name = version.original_name
        temp_file.trial_balance_stored_name = version.stored_filename
        temp_file.trial_balance_uploaded_at = version.uploaded_at
        temp_file.trial_balance_note = version.note
        temp_file.trial_balance_selected_sheet = version.selected_sheet
        temp_file.trial_balance_header_row_index = version.header_row_index
        temp_file.trial_balance_mapping_json = version.mapping_json
        temp_file.trial_balance_row_decisions_json = version.row_decisions_json
        temp_file.trial_balance_account_tabs_json = version.account_tabs_json
        temp_file.trial_balance_manual_rows_json = version.manual_rows_json
        preview = self.get_trial_balance_preview(temp_file)
        if not preview or not preview.get('standardized_preview', {}).get('available'):
            return {}
        snapshot: dict[str, dict[str, dict[str, str]]] = {'name': {}, 'code': {}}
        for row in preview['standardized_preview']['standard_model']['rows']:
            row_uid = str(row.get('row_uid') or '').strip()
            if not row_uid:
                continue
            normalized_name = self.classification_service.normalize_account_lookup_name(str(row.get('account_name') or row.get('account_display') or ''))
            if normalized_name and normalized_name not in snapshot['name']:
                snapshot['name'][normalized_name] = {'row_uid': row_uid}
            normalized_code = self.classification_service.normalize_account_code_lookup(str(row.get('account_code') or ''))
            if normalized_code and normalized_code not in snapshot['code']:
                snapshot['code'][normalized_code] = {'row_uid': row_uid}
        return snapshot

    def _normalize_account_lookup_name_DEPRECATED(self, value: str) -> str:
        normalized = str(value or '').strip().lower()
        if not normalized:
            return ''
        replacements = {
            'أ': 'ا', 'إ': 'ا', 'آ': 'ا', 'ٱ': 'ا',
            'ى': 'ي', 'ؤ': 'و', 'ئ': 'ي', 'ة': 'ه',
        }
        for source, target in replacements.items():
            normalized = normalized.replace(source, target)
        normalized = normalized.replace('ـ', '')
        normalized = re.sub(r'[\u064b-\u065f\u0670]', '', normalized)
        normalized = re.sub(r'[^\w\s]', ' ', normalized)
        normalized = re.sub(r'\s+', ' ', normalized).strip()
        return normalized

    def _normalize_account_code_lookup_DEPRECATED(self, value: str) -> str:
        normalized = str(value or '').strip().lower()
        if not normalized:
            return ''
        normalized = re.sub(r'[^a-z0-9]+', '', normalized)
        return normalized

    def _infer_statement_from_main_tab_DEPRECATED(self, main_tab: str) -> str:
        main_value = str(main_tab or '').strip()
        if not main_value or main_value == 'غير مبوب':
            return 'غير مبوب'
        for statement_name, options in self.get_account_main_tab_map().items():
            if main_value in options:
                return statement_name
        if main_value in {'الأصول', 'الخصوم', 'حقوق الملكية'}:
            return 'المركز المالي'
        if main_value in {'الإيرادات', 'المصروفات'}:
            return 'قائمة الدخل'
        return 'غير مبوب'
