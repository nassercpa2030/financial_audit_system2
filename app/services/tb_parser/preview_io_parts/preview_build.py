from __future__ import annotations

from pathlib import Path
from typing import Any

from app.models.engagement_file import EngagementFile


class TBParserPreviewBuildMixin:
    def build_preview(
        self,
        *,
        engagement_file: EngagementFile,
        file_path: Path | None,
        selected_sheet_name: str | None = None,
        header_row_number: int | None = None,
        preview_rows: int = 12,
    ) -> dict[str, Any] | None:
        if file_path is None:
            return None

        effective_sheet_name = selected_sheet_name or engagement_file.trial_balance_selected_sheet
        stored_sheet_name = engagement_file.trial_balance_selected_sheet
        stored_header_row_number = (
            int(engagement_file.trial_balance_header_row_index) + 1
            if engagement_file.trial_balance_header_row_index is not None
            else None
        )
        sheet_changed = bool(selected_sheet_name and stored_sheet_name and selected_sheet_name != stored_sheet_name)
        if header_row_number is not None:
            effective_header_row_number = header_row_number
        elif sheet_changed:
            effective_header_row_number = None
        else:
            effective_header_row_number = stored_header_row_number

        extension = file_path.suffix.lower()
        if extension == '.csv':
            import pandas as pd
            dataframe = pd.read_csv(file_path, header=None, dtype=object, keep_default_na=False)
            return self._build_preview_payload(
                dataframe=dataframe,
                engagement_file=engagement_file,
                extension=extension,
                selected_sheet_name=None,
                sheet_names=[],
                preview_rows=preview_rows,
                manual_header_row_number=effective_header_row_number,
            )

        if extension in {'.xlsx', '.xls'}:
            return self._read_excel_preview(
                file_path=file_path,
                engagement_file=engagement_file,
                selected_sheet_name=effective_sheet_name,
                preview_rows=preview_rows,
                manual_header_row_number=effective_header_row_number,
            )

        raise ValueError('صيغة ملف ميزان المراجعة غير مدعومة للمعاينة.')
