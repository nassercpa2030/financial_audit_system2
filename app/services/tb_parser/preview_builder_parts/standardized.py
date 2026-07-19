from __future__ import annotations

from typing import Any

import pandas as pd

from app.models.engagement_file import EngagementFile


class TBParserPreviewStandardizedMixin:
    def _build_standardized_preview(
        self,
        *,
        engagement_file: EngagementFile,
        normalized: pd.DataFrame,
        header_detection: dict[str, Any],
        preview_rows: int,
        saved_mapping: dict[str, str],
        row_decisions: dict[str, str],
        account_tabs: dict[str, dict[str, str]],
    ) -> dict[str, Any]:
        if not header_detection.get('found'):
            return {
                'available': False,
                'headers': [],
                'rows': [],
                'data_rows_count': 0,
                'source_row_numbers': [],
                'column_options': [],
                'mapping': {},
                'suggested_mapping': {},
                'mapping_preview_rows': [],
            }

        header_index = int(header_detection['header_row_index'])
        header_values = [self._normalize_preview_cell_value(value).strip() for value in normalized.iloc[header_index].tolist()]
        cleaned_headers = self._make_unique_headers(header_values)
        column_options = [
            {'index': index, 'label': cleaned_headers[index], 'source_name': header_values[index] or cleaned_headers[index]}
            for index in range(len(cleaned_headers))
        ]

        data_frame = normalized.iloc[header_index + 1 :].copy().reset_index(drop=True)
        if not data_frame.empty:
            data_frame = data_frame.loc[(data_frame.astype(str).apply(lambda row: row.str.strip().ne('').any(), axis=1))]
            data_frame = data_frame.reset_index(drop=True)

        preview_frame = data_frame.head(preview_rows)
        preview_rows_data: list[list[str]] = []
        source_row_numbers: list[int] = []
        for row_offset, (_, row) in enumerate(preview_frame.iterrows(), start=1):
            preview_rows_data.append([self._normalize_preview_cell_value(value) for value in row.tolist()])
            source_row_numbers.append(header_index + 1 + row_offset)

        suggested_mapping = self._mapping_service.suggest_column_mapping(cleaned_headers)
        effective_mapping = dict(suggested_mapping)
        effective_mapping.update({key: value for key, value in saved_mapping.items() if value.isdigit()})
        mapping_preview_rows = self._mapping_service.build_mapping_preview_rows(
            rows=preview_rows_data,
            mapping=effective_mapping,
            headers=cleaned_headers,
        )
        standard_model = self._standardized_model_builder(
            engagement_file=engagement_file,
            data_frame=data_frame,
            mapping=effective_mapping,
            headers=cleaned_headers,
            row_decisions=row_decisions,
            account_tabs=account_tabs,
        )

        return {
            'available': bool(cleaned_headers),
            'headers': cleaned_headers,
            'rows': preview_rows_data,
            'data_rows_count': int(data_frame.shape[0]),
            'source_row_numbers': source_row_numbers,
            'column_options': column_options,
            'mapping': effective_mapping,
            'suggested_mapping': suggested_mapping,
            'mapping_preview_rows': mapping_preview_rows,
            'standard_model': standard_model,
        }
