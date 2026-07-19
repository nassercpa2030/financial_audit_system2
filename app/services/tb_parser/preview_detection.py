from __future__ import annotations

from typing import Any

import pandas as pd


class TBParserPreviewDetectionMixin:
    def _detect_header_row(self, dataframe: pd.DataFrame) -> dict[str, Any]:
        if dataframe.empty:
            return {
                'found': False,
                'header_row_number': None,
                'confidence_label': 'منخفضة',
                'score': 0,
                'reason': 'الملف لا يحتوي بيانات قابلة للفحص.',
            }

        candidate_limit = min(len(dataframe), 15)
        best_candidate: dict[str, Any] | None = None
        keywords = {
            'الحساب', 'اسم', 'البيان', 'مدين', 'دائن', 'الرصيد', 'افتتاحي', 'نهائي', 'كود',
            'account', 'name', 'description', 'debit', 'credit', 'balance', 'opening', 'closing', 'code',
        }

        for index in range(candidate_limit):
            row_values = [self._normalize_preview_cell_value(value) for value in dataframe.iloc[index].tolist()]
            stripped_values = [value.strip() for value in row_values]
            non_empty_values = [value for value in stripped_values if value]
            non_empty_count = len(non_empty_values)
            if non_empty_count < 2:
                continue

            text_count = sum(1 for value in non_empty_values if not self._looks_numeric(value))
            numeric_count = sum(1 for value in non_empty_values if self._looks_numeric(value))
            keyword_hits = sum(1 for value in non_empty_values if any(keyword in value.lower() for keyword in keywords))
            filled_positions = [pos for pos, value in enumerate(stripped_values) if value]

            following_numeric_support = 0
            for offset in range(1, 3):
                next_index = index + offset
                if next_index >= len(dataframe):
                    break
                next_values = [self._normalize_preview_cell_value(value).strip() for value in dataframe.iloc[next_index].tolist()]
                following_numeric_support += sum(
                    1 for pos in filled_positions if pos < len(next_values) and self._looks_numeric(next_values[pos])
                )

            score = (text_count * 2) + (keyword_hits * 3) + following_numeric_support - (numeric_count * 2)
            candidate = {
                'found': True,
                'header_row_index': index,
                'header_row_number': index + 1,
                'confidence_label': 'مرتفعة' if score >= 12 else 'متوسطة' if score >= 7 else 'منخفضة',
                'score': score,
                'reason': f'تم ترشيح هذا الصف لأنه يحتوي على {text_count} خانات نصية و {keyword_hits} مؤشرات قوية على أسماء أعمدة، وتدعمه صفوف لاحقة رقمية.',
                'raw_values': stripped_values,
            }
            if best_candidate is None or score > best_candidate['score']:
                best_candidate = candidate

        if best_candidate is not None:
            return best_candidate

        return {
            'found': False,
            'header_row_number': None,
            'confidence_label': 'منخفضة',
            'score': 0,
            'reason': 'لم نتمكن من ترشيح صف عناوين بثقة كافية. اختر الصف يدويًا قبل المتابعة.',
        }

    def _merge_manual_header_choice(
        self,
        *,
        normalized: pd.DataFrame,
        detected_header: dict[str, Any],
        manual_header_row_number: int | None,
    ) -> dict[str, Any]:
        if manual_header_row_number is None:
            return detected_header
        if manual_header_row_number < 1 or manual_header_row_number > len(normalized):
            raise ValueError('رقم صف العناوين المختار خارج حدود الملف.')

        row_index = manual_header_row_number - 1
        row_values = [self._normalize_preview_cell_value(value).strip() for value in normalized.iloc[row_index].tolist()]
        return {
            'found': True,
            'header_row_index': row_index,
            'header_row_number': manual_header_row_number,
            'confidence_label': 'يدوي',
            'score': detected_header.get('score', 0),
            'reason': 'تم اعتماد هذا الصف يدويًا ليكون صف العناوين المستخدم في المعاينة والربط.',
            'raw_values': row_values,
            'manual_override': True,
        }
