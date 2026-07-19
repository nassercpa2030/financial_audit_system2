from __future__ import annotations

from typing import Any

import pandas as pd

from app.models.engagement_file import EngagementFile


class StandardizedModelSourceItemsMixin:
    def _build_standardized_source_items(self, *, engagement_file: EngagementFile, data_frame: pd.DataFrame, mapping: dict[str, str]) -> list[dict[str, Any]]:
        def get_by_mapping(row_values: list[str], key: str) -> str:
            index_value = mapping.get(key)
            if index_value is None or not index_value.isdigit():
                return ""
            index = int(index_value)
            return row_values[index] if index < len(row_values) else ""

        source_items: list[dict[str, Any]] = []
        for source_index, (_, row) in enumerate(data_frame.iterrows(), start=1):
            row_values = [self._normalize_preview_cell_value(value) for value in row.tolist()]
            source_items.append({
                "row_uid": f"r{source_index}",
                "source_row_number": source_index,
                "after_row_uid": None,
                "is_manual": False,
                "account_display": get_by_mapping(row_values, "account_display"),
                "account_code": get_by_mapping(row_values, "account_code"),
                "account_name": get_by_mapping(row_values, "account_name"),
                "opening_debit": self._parse_numeric_value(get_by_mapping(row_values, "opening_debit")),
                "opening_credit": self._parse_numeric_value(get_by_mapping(row_values, "opening_credit")),
                "period_debit": self._parse_numeric_value(get_by_mapping(row_values, "period_debit")),
                "period_credit": self._parse_numeric_value(get_by_mapping(row_values, "period_credit")),
                "closing_debit": self._parse_numeric_value(get_by_mapping(row_values, "closing_debit")),
                "closing_credit": self._parse_numeric_value(get_by_mapping(row_values, "closing_credit")),
                "closing_balance": self._parse_numeric_value(get_by_mapping(row_values, "closing_balance")),
            })

        manual_rows = self._load_manual_rows(engagement_file.trial_balance_manual_rows_json)
        if not manual_rows:
            return source_items

        manual_after: dict[str, list[dict[str, Any]]] = {}
        trailing_manual_rows: list[dict[str, Any]] = []
        for manual in manual_rows:
            anchor = str(manual.get('after_row_uid') or '').strip()
            if anchor:
                manual_after.setdefault(anchor, []).append(manual)
            else:
                trailing_manual_rows.append(manual)
        expanded_source_items: list[dict[str, Any]] = []
        for item in source_items:
            expanded_source_items.append(item)
            expanded_source_items.extend(manual_after.get(item['row_uid'], []))
        expanded_source_items.extend(trailing_manual_rows)
        return expanded_source_items
