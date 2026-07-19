from __future__ import annotations

import re

from app.core.database import DETAIL_TAB_EN_MAP, MAIN_TAB_EN_MAP, STATEMENT_NAME_EN_MAP, SUB_TAB_EN_MAP


class ClassificationCanonicalizationMixin:
    def _normalize_classification_label_text(self, value: str | None) -> str:
        text = str(value or '').strip().lower()
        if not text:
            return ''
        replacements = {
            'أ': 'ا', 'إ': 'ا', 'آ': 'ا', 'ٱ': 'ا',
            'ى': 'ي', 'ؤ': 'و', 'ئ': 'ي', 'ة': 'ه',
        }
        for source, target in replacements.items():
            text = text.replace(source, target)
        text = text.replace('_', ' ').replace('-', ' ')
        text = re.sub(r'[ً-ٰٟ]', '', text)
        text = re.sub(r'[^\w\s]', ' ', text)
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    def _resolve_canonical_label(self, value: str | None, candidates: list[str], *, english_map: dict[str, str] | None = None, alias_map: dict[str, str] | None = None) -> str:
        raw = ' '.join(str(value or '').strip().replace('_', ' ').replace('-', ' ').split())
        if not raw:
            return ''
        if raw in candidates:
            return raw
        normalized_raw = self._normalize_classification_label_text(raw)
        candidate_lookup = {self._normalize_classification_label_text(candidate): candidate for candidate in candidates if str(candidate or '').strip()}
        if normalized_raw in candidate_lookup:
            return candidate_lookup[normalized_raw]
        reverse_english = {
            self._normalize_classification_label_text(en_value): ar_value
            for ar_value, en_value in (english_map or {}).items()
            if str(ar_value or '').strip() and str(en_value or '').strip()
        }
        if normalized_raw in reverse_english:
            return reverse_english[normalized_raw]
        if alias_map and normalized_raw in alias_map:
            return alias_map[normalized_raw]
        return raw

    def canonicalize_statement_tab_label(self, value: str | None) -> str:
        alias_map = {
            self._normalize_classification_label_text('قائمه الربح او الخساره'): 'قائمة الدخل',
            self._normalize_classification_label_text('قائمة الربح أو الخسارة'): 'قائمة الدخل',
            self._normalize_classification_label_text('ميزانية'): 'المركز المالي',
            self._normalize_classification_label_text('قائمة المركز المالي'): 'المركز المالي',
            self._normalize_classification_label_text('balance sheet'): 'المركز المالي',
            self._normalize_classification_label_text('income statement'): 'قائمة الدخل',
        }
        return self._resolve_canonical_label(value, self.get_account_statement_options(), english_map=STATEMENT_NAME_EN_MAP, alias_map=alias_map)

    def canonicalize_main_tab_label(self, value: str | None) -> str:
        candidates = self.get_account_main_tab_options()
        alias_map = {
            self._normalize_classification_label_text('اصل'): 'الأصول',
            self._normalize_classification_label_text('اصول'): 'الأصول',
            self._normalize_classification_label_text('خصوم'): 'الخصوم',
            self._normalize_classification_label_text('حقوق ملكية'): 'حقوق الملكية',
            self._normalize_classification_label_text('حقوق الملكيه'): 'حقوق الملكية',
            self._normalize_classification_label_text('ايرادات'): 'الإيرادات',
            self._normalize_classification_label_text('ايراد'): 'الإيرادات',
            self._normalize_classification_label_text('مصاريف'): 'المصروفات',
            self._normalize_classification_label_text('مصروفات'): 'المصروفات',
            self._normalize_classification_label_text('cost of sales'): 'تكلفة المبيعات',
        }
        return self._resolve_canonical_label(value, candidates, english_map=MAIN_TAB_EN_MAP, alias_map=alias_map)

    def canonicalize_sub_tab_label(self, value: str | None) -> str:
        candidates: list[str] = ['غير محدد']
        for items in self.get_account_sub_tab_map().values():
            candidates.extend(items)
        alias_map = {
            self._normalize_classification_label_text('متداول'): 'متداولة',
            self._normalize_classification_label_text('متداوله'): 'متداولة',
            self._normalize_classification_label_text('غير متداول'): 'غير متداولة',
            self._normalize_classification_label_text('غير متداوله'): 'غير متداولة',
            self._normalize_classification_label_text('تشغيليه'): 'إيرادات تشغيلية',
            self._normalize_classification_label_text('ايرادات تشغيليه'): 'إيرادات تشغيلية',
            self._normalize_classification_label_text('اداريه وعموميه'): 'مصروفات إدارية وعمومية',
            self._normalize_classification_label_text('تكلفة المبيعات'): 'تكلفة المبيعات',
        }
        return self._resolve_canonical_label(value, list(dict.fromkeys(candidates)), english_map=SUB_TAB_EN_MAP, alias_map=alias_map)

    def canonicalize_detail_tab_label(self, value: str | None) -> str:
        candidates: list[str] = ['غير محدد']
        for items in self.get_account_detail_tab_map().values():
            candidates.extend(items)
        alias_map = {
            self._normalize_classification_label_text('نقديه'): 'نقدية',
            self._normalize_classification_label_text('بنوك'): 'بنوك',
            self._normalize_classification_label_text('عملاء'): 'عملاء',
            self._normalize_classification_label_text('موردين'): 'موردون',
            self._normalize_classification_label_text('موردون'): 'موردون',
            self._normalize_classification_label_text('اصول ثابته'): 'أصول ثابتة',
            self._normalize_classification_label_text('اهلاك'): 'استهلاك',
            self._normalize_classification_label_text('مجمع اهلاك'): 'مجمع إهلاك',
            self._normalize_classification_label_text('مجمع الاستهلاك'): 'مجمع إهلاك',
            self._normalize_classification_label_text('زكاه وضريبه'): 'زكاة وضريبة',
        }
        return self._resolve_canonical_label(value, list(dict.fromkeys(candidates)), english_map=DETAIL_TAB_EN_MAP, alias_map=alias_map)

    def canonicalize_imported_classification_payload(self, *, statement_tab: str | None, main_tab: str | None, sub_tab: str | None, detail_tab: str | None) -> dict[str, str]:
        clean_statement = self.canonicalize_statement_tab_label(statement_tab)
        clean_main = self.canonicalize_main_tab_label(main_tab)
        clean_sub = self.canonicalize_sub_tab_label(sub_tab)
        clean_detail = self.canonicalize_detail_tab_label(detail_tab)
        if not clean_statement and clean_main:
            clean_statement = self._infer_statement_from_main_tab(clean_main)
        return {
            'statement_tab': clean_statement,
            'main_tab': clean_main,
            'sub_tab': clean_sub,
            'detail_tab': clean_detail,
        }
