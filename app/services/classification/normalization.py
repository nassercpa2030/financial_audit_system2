"""Account name and code normalization extracted from ClassificationService."""
from __future__ import annotations

import re


class NormalizationMixin:
    """Methods for normalizing Arabic account names and codes for lookup."""

    def normalize_account_lookup_name(self, value: str) -> str:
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
        normalized = re.sub(r'[ً-ٰٟ]', '', normalized)
        normalized = re.sub(r'[^\w\s]', ' ', normalized)
        normalized = re.sub(r'\s+', ' ', normalized).strip()
        return normalized

    def normalize_account_code_lookup(self, value: str) -> str:
        normalized = str(value or '').strip().lower()
        if not normalized:
            return ''
        return re.sub(r'[^a-z0-9]+', '', normalized)

    def infer_statement_from_main_tab(self, main_tab: str) -> str:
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
