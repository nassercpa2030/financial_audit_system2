from __future__ import annotations

from typing import Any

import pandas as pd


class TBParserUtilsMixin:
    def _make_unique_headers(self, header_values: list[str]) -> list[str]:
        unique_headers: list[str] = []
        counts: dict[str, int] = {}
        for index, raw_value in enumerate(header_values, start=1):
            base = raw_value.strip() or f'عمود {index}'
            count = counts.get(base, 0) + 1
            counts[base] = count
            if count == 1:
                unique_headers.append(base)
            else:
                unique_headers.append(f'{base} ({count})')
        return unique_headers

    def _looks_numeric(self, value: str) -> bool:
        compact = value.replace(',', '').replace('٬', '').replace(' ', '')
        if not compact:
            return False
        compact = compact.replace('(', '-').replace(')', '')
        return bool(__import__('re').fullmatch(r'-?\d+(\.\d+)?', compact))

    def _normalize_preview_cell_value(self, value: Any) -> str:
        if value is None:
            return ''
        if isinstance(value, float):
            if pd.isna(value):
                return ''
            if value.is_integer():
                return str(int(value))
            return f'{value:.2f}'.rstrip('0').rstrip('.')
        if isinstance(value, int):
            return str(value)
        if isinstance(value, str):
            return value.strip()
        if pd.isna(value):
            return ''
        return str(value).strip()

    def _get_file_type_label(self, extension: str) -> str:
        return {
            '.csv': 'CSV',
            '.xlsx': 'Excel',
            '.xls': 'Excel قديم',
        }.get(extension, extension.upper().lstrip('.'))
