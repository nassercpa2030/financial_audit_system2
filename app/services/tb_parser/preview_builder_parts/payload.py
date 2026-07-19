from __future__ import annotations

from typing import Any

import pandas as pd

from app.models.engagement_file import EngagementFile


class TBParserPreviewPayloadMixin:
    def _build_preview_payload(
        self,
        *,
        dataframe: pd.DataFrame,
        engagement_file: EngagementFile,
        extension: str,
        selected_sheet_name: str | None,
        sheet_names: list[str],
        preview_rows: int,
        manual_header_row_number: int | None,
    ) -> dict[str, Any]:
        normalized = dataframe.copy().fillna('')
        row_count = int(normalized.shape[0])
        column_count = int(normalized.shape[1])
        raw_preview_frame = normalized.head(preview_rows)

        raw_headers = [f'عمود {index}' for index in range(1, column_count + 1)]
        raw_preview_rows = [
            [self._normalize_preview_cell_value(value) for value in row.tolist()]
            for _, row in raw_preview_frame.iterrows()
        ]

        non_empty_preview_rows = sum(1 for row in raw_preview_rows if any(str(cell).strip() for cell in row))
        non_empty_columns = 0
        if column_count > 0 and row_count > 0:
            non_empty_columns = int((normalized.astype(str).apply(lambda col: col.str.strip().ne('').any())).sum())

        detected_header = self._detect_header_row(normalized)
        header_detection = self._merge_manual_header_choice(
            normalized=normalized,
            detected_header=detected_header,
            manual_header_row_number=manual_header_row_number,
        )
        standardized_preview = self._build_standardized_preview(
            engagement_file=engagement_file,
            normalized=normalized,
            header_detection=header_detection,
            preview_rows=preview_rows,
            saved_mapping=self._load_mapping(getattr(engagement_file, 'trial_balance_mapping_json', None)),
            row_decisions=self._load_mapping(getattr(engagement_file, 'trial_balance_row_decisions_json', None)),
            account_tabs=self._load_account_tabs(getattr(engagement_file, 'trial_balance_account_tabs_json', None)),
        )

        note = 'المعاينة الخام ما زالت ظاهرة كما وردت من الملف، والمعاينة الثانية تعتمد على صف العناوين المعتمد حاليًا.'
        if header_detection.get('manual_override'):
            note = 'المعاينة الثانية تعتمد على صف عناوين اخترته يدويًا، وهذا طبيعي عندما لا يكون الهيدر في أول الملف.'
        elif not standardized_preview['available']:
            note = 'تمت قراءة الملف خامًا، لكن يلزم الآن اعتماد صف عناوين يدويًا قبل ربط الأعمدة.'

        return {
            'file_name': getattr(engagement_file, 'trial_balance_original_name', ''),
            'file_type_label': self._get_file_type_label(extension),
            'extension': extension,
            'sheet_names': sheet_names,
            'total_sheets': len(sheet_names),
            'selected_sheet_name': selected_sheet_name,
            'total_rows': row_count,
            'total_columns': column_count,
            'non_empty_columns': non_empty_columns,
            'preview_row_limit': preview_rows,
            'non_empty_preview_rows': non_empty_preview_rows,
            'headers': raw_headers,
            'rows': raw_preview_rows,
            'preview_available': bool(raw_preview_rows),
            'note': note,
            'header_detection': header_detection,
            'standardized_preview': standardized_preview,
            'mapping_fields': self._get_mapping_fields(),
        }
