from __future__ import annotations

from pathlib import Path

from app.models.engagement_file import EngagementFile


class TBParserPreviewExtractMixin:
    def extract_uploaded_account_tabs(
        self,
        *,
        engagement_file: EngagementFile,
        file_path: Path | None,
    ) -> list[dict[str, str]]:
        if file_path is None:
            return []
        preview = self.build_preview(
            engagement_file=engagement_file,
            file_path=file_path,
            selected_sheet_name=engagement_file.trial_balance_selected_sheet,
            header_row_number=(int(engagement_file.trial_balance_header_row_index) + 1) if engagement_file.trial_balance_header_row_index is not None else None,
            preview_rows=1,
        )
        if not preview:
            return []
        header_detection = preview.get('header_detection') or {}
        if not header_detection.get('found'):
            return []
        header_index = int(header_detection['header_row_index'])
        normalized = self._read_normalized_frame(file_path=file_path, selected_sheet_name=engagement_file.trial_balance_selected_sheet)
        cleaned_headers = self._make_unique_headers([self._normalize_preview_cell_value(value).strip() for value in normalized.iloc[header_index].tolist()])
        column_map = self._detect_imported_tab_columns(cleaned_headers)
        saved_mapping = self._load_mapping(getattr(engagement_file, 'trial_balance_mapping_json', None))
        for key in ['statement_tab', 'main_tab', 'sub_tab', 'detail_tab']:
            raw_index = str(saved_mapping.get(key) or '').strip()
            if key not in column_map and raw_index.isdigit():
                column_map[key] = int(raw_index)
        if not column_map:
            return []
        data_frame = normalized.iloc[header_index + 1 :].copy().reset_index(drop=True)
        if not data_frame.empty:
            data_frame = data_frame.loc[(data_frame.astype(str).apply(lambda row: row.str.strip().ne('').any(), axis=1))]
            data_frame = data_frame.reset_index(drop=True)
        imported: list[dict[str, str]] = []
        for idx, (_, row) in enumerate(data_frame.iterrows(), start=1):
            row_values = [self._normalize_preview_cell_value(value) for value in row.tolist()]
            imported.append({
                'row_uid': f'r{idx}',
                'statement_tab': row_values[column_map['statement_tab']] if 'statement_tab' in column_map and column_map['statement_tab'] < len(row_values) else '',
                'main_tab': row_values[column_map['main_tab']] if 'main_tab' in column_map and column_map['main_tab'] < len(row_values) else '',
                'sub_tab': row_values[column_map['sub_tab']] if 'sub_tab' in column_map and column_map['sub_tab'] < len(row_values) else '',
                'detail_tab': row_values[column_map['detail_tab']] if 'detail_tab' in column_map and column_map['detail_tab'] < len(row_values) else '',
            })
        return imported

    def _detect_imported_tab_columns(self, headers: list[str]) -> dict[str, int]:
        def normalize(value: str) -> str:
            return ' '.join(str(value or '').strip().lower().replace('_', ' ').replace('-', ' ').split())
        aliases = {
            'statement_tab': {'تبويب قائمة', 'القائمة', 'statement tab', 'statement', 'financial statement'},
            'main_tab': {'تبويب مستوى اول', 'تبويب مستوى أول', 'التصنيف الرئيسي', 'المستوى الاول', 'المستوى الأول', 'main tab', 'main'},
            'sub_tab': {'تبويب مستوى ثاني', 'المستوى الثاني', 'sub tab', 'sub', 'level 2'},
            'detail_tab': {'تبويب مستوى ثالث', 'المستوى الثالث', 'detail tab', 'detail', 'level 3'},
        }
        mapping: dict[str, int] = {}
        normalized_headers = [normalize(header) for header in headers]
        for key, candidates in aliases.items():
            normalized_candidates = {normalize(candidate) for candidate in candidates}
            for index, header in enumerate(normalized_headers):
                if header in normalized_candidates:
                    mapping[key] = index
                    break
        return mapping
