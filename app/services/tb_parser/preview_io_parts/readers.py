from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from app.models.engagement_file import EngagementFile


class TBParserPreviewReaderMixin:
    def _read_normalized_frame(self, *, file_path: Path, selected_sheet_name: str | None) -> pd.DataFrame:
        extension = file_path.suffix.lower()
        if extension == '.csv':
            return pd.read_csv(file_path, header=None, dtype=object, keep_default_na=False).copy().fillna('')
        if extension in {'.xlsx', '.xls'}:
            if extension == '.xls':
                with pd.ExcelFile(file_path) as excel_file:
                    active_sheet = selected_sheet_name if selected_sheet_name in excel_file.sheet_names else excel_file.sheet_names[0]
                    return pd.read_excel(
                        excel_file,
                        sheet_name=active_sheet,
                        header=None,
                        dtype=object,
                        keep_default_na=False,
                        engine=None,
                    ).copy().fillna('')
            else:
                with pd.ExcelFile(file_path, engine='openpyxl') as excel_file:
                    active_sheet = selected_sheet_name if selected_sheet_name in excel_file.sheet_names else excel_file.sheet_names[0]
                    return pd.read_excel(
                        excel_file,
                        sheet_name=active_sheet,
                        header=None,
                        dtype=object,
                        keep_default_na=False,
                        engine='openpyxl',
                    ).copy().fillna('')
        raise ValueError('صيغة ملف ميزان المراجعة غير مدعومة للمعاينة.')

    def _read_excel_preview(
        self,
        *,
        file_path: Path,
        engagement_file: EngagementFile,
        selected_sheet_name: str | None,
        preview_rows: int,
        manual_header_row_number: int | None,
    ) -> dict[str, Any]:
        try:
            if file_path.suffix.lower() == '.xls':
                with pd.ExcelFile(file_path) as excel_file:
                    sheet_names = list(excel_file.sheet_names)
                    if not sheet_names:
                        raise ValueError('Excel file contains no readable sheets.')
                    active_sheet = selected_sheet_name if selected_sheet_name in sheet_names else sheet_names[0]
                    try:
                        dataframe = pd.read_excel(
                            excel_file,
                            sheet_name=active_sheet,
                            header=None,
                            dtype=object,
                            keep_default_na=False,
                            engine=None,
                        )
                    except ImportError as exc:
                        raise ValueError('Required sheet cannot be read from Excel file because required library is not installed in current environment.') from exc
                    except Exception as exc:
                        raise ValueError(f'Required sheet cannot be read from Excel file: {exc}') from exc
            else:
                with pd.ExcelFile(file_path, engine='openpyxl') as excel_file:
                    sheet_names = list(excel_file.sheet_names)
                    if not sheet_names:
                        raise ValueError('Excel file contains no readable sheets.')
                    active_sheet = selected_sheet_name if selected_sheet_name in sheet_names else sheet_names[0]
                    try:
                        dataframe = pd.read_excel(
                            excel_file,
                            sheet_name=active_sheet,
                            header=None,
                            dtype=object,
                            keep_default_na=False,
                            engine='openpyxl',
                        )
                    except ImportError as exc:
                        raise ValueError('Required sheet cannot be read from Excel file because required library is not installed in current environment.') from exc
                    except Exception as exc:
                        raise ValueError(f'Required sheet cannot be read from Excel file: {exc}') from exc
        except ImportError as exc:
            raise ValueError('Excel file cannot be read because required library is not installed in current environment. Install requirements and retry.') from exc
        except Exception as exc:
            raise ValueError(f'Failed to open uploaded Excel file: {exc}') from exc

        return self._build_preview_payload(
            dataframe=dataframe,
            engagement_file=engagement_file,
            extension=file_path.suffix.lower(),
            selected_sheet_name=active_sheet,
            sheet_names=sheet_names,
            preview_rows=preview_rows,
            manual_header_row_number=manual_header_row_number,
        )
