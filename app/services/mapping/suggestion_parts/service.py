from __future__ import annotations

from .classifiers import classify_side
from .constants import CLASSIFICATION_FIELDS, COLUMN_MAPPING_FIELDS, REQUIRED_ACCOUNTING_FIELDS
from .helpers import claim, contains_any


class MappingSuggestionsMixin:
    COLUMN_MAPPING_FIELDS = COLUMN_MAPPING_FIELDS
    REQUIRED_ACCOUNTING_FIELDS = REQUIRED_ACCOUNTING_FIELDS
    CLASSIFICATION_FIELDS = CLASSIFICATION_FIELDS

    def suggest_column_mapping(self, headers: list[str]) -> dict[str, str]:
        suggestions: dict[str, str] = {}
        normalized_headers = [header.lower().strip() for header in headers]
        used_indices: set[int] = set()

        claim(
            suggestions,
            used_indices,
            normalized_headers,
            'account_name',
            next(
                (
                    index
                    for index, header in enumerate(normalized_headers)
                    if header and ('اسم الحساب' in header or ('اسم' in header and 'الحساب' in header) or header == 'name')
                ),
                None,
            ),
        )
        claim(
            suggestions,
            used_indices,
            normalized_headers,
            'account_code',
            next(
                (
                    index
                    for index, header in enumerate(normalized_headers)
                    if header and contains_any(header, ['رمز الحساب', 'رقم الحساب', 'كود الحساب', 'account code', 'account number'])
                ),
                None,
            ),
        )
        if 'account_name' not in suggestions and 'account_code' not in suggestions:
            claim(
                suggestions,
                used_indices,
                normalized_headers,
                'account_display',
                next(
                    (
                        index
                        for index, header in enumerate(normalized_headers)
                        if header and contains_any(header, ['الحساب', 'البيان', 'description', 'account'])
                        and not contains_any(header, ['اسم', 'رمز', 'رقم', 'كود', 'code', 'name'])
                    ),
                    None,
                ),
            )

        debit_indices = [index for index, header in enumerate(normalized_headers) if header and 'مدين' in header and index not in used_indices]
        credit_indices = [index for index, header in enumerate(normalized_headers) if header and 'دائن' in header and index not in used_indices]
        classify_side(indices=debit_indices, field_sequence=['opening_debit', 'period_debit', 'closing_debit'], normalized_headers=normalized_headers, suggestions=suggestions, used_indices=used_indices)
        classify_side(indices=credit_indices, field_sequence=['opening_credit', 'period_credit', 'closing_credit'], normalized_headers=normalized_headers, suggestions=suggestions, used_indices=used_indices)

        if 'closing_debit' not in suggestions and 'closing_credit' not in suggestions:
            claim(
                suggestions,
                used_indices,
                normalized_headers,
                'closing_balance',
                next(
                    (
                        index
                        for index, header in enumerate(normalized_headers)
                        if index not in used_indices and header and contains_any(header, ['الرصيد', 'balance', 'net', 'صافي'])
                    ),
                    None,
                ),
            )

        classification_aliases = {
            'statement_tab': ['تبويب قائمة', 'القائمة', 'statement tab', 'statement', 'financial statement'],
            'main_tab': ['تبويب مستوى اول', 'تبويب مستوى أول', 'التبويب الرئيسي', 'التصنيف الرئيسي', 'المستوى الاول', 'المستوى الأول', 'main tab', 'main'],
            'sub_tab': ['تبويب مستوى ثاني', 'التبويب الفرعي', 'المستوى الثاني', 'sub tab', 'sub', 'level 2'],
            'detail_tab': ['تبويب مستوى ثالث', 'التبويب التفصيلي', 'المستوى الثالث', 'detail tab', 'detail', 'level 3'],
        }
        for field_key, aliases in classification_aliases.items():
            claim(
                suggestions,
                used_indices,
                normalized_headers,
                field_key,
                next(
                    (index for index, header in enumerate(normalized_headers) if header and contains_any(header, aliases)),
                    None,
                ),
                reserve=False,
            )

        return suggestions
