from __future__ import annotations

from typing import Any

from .columns import EquityColumnMixin


class EquityRowFormattingMixin(EquityColumnMixin):
    def _format_row(self, label: str, values: dict[str, float], row_code: str | None = None) -> dict[str, Any]:
        ordered_values = [self.format_signed_amount(values.get(key, 0.0)) for key, _title in self.COLUMN_ORDER]
        total = sum(values.get(key, 0.0) for key, _title in self.COLUMN_ORDER)
        ordered_values.append(self.format_signed_amount(total))
        return {
            "label": label,
            "values": ordered_values,
            "total_value": total,
            "raw_values": {key: values.get(key, 0.0) for key, _title in self.COLUMN_ORDER},
            "row_code": row_code,
        }

    def _movement_row(self, label: str, base: dict[str, float], row_code: str | None = None) -> dict[str, Any] | None:
        row = self._format_row(label, base, row_code)
        if abs(self.to_float(row.get("total_value"))) < 1e-9:
            return None
        return row
