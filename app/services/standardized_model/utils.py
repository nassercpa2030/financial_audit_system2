from __future__ import annotations

from typing import Any
import math


class StandardizedModelUtilsMixin:
        def _make_unique_headers(self, header_values: list[str]) -> list[str]:
            result: list[str] = []
            seen: dict[str, int] = {}
            for index, value in enumerate(header_values, start=1):
                base_value = value or f"عمود {index}"
                if base_value not in seen:
                    seen[base_value] = 1
                    result.append(base_value)
                    continue
                seen[base_value] += 1
                result.append(f"{base_value} ({seen[base_value]})")
            return result

        def _looks_numeric(self, value: str) -> bool:
            normalized_value = value.strip().replace(",", "")
            if not normalized_value:
                return False
            try:
                float(normalized_value)
                return True
            except ValueError:
                return False

        def _normalize_preview_cell_value(self, value: Any) -> str:
            if value is None:
                return ""
            if isinstance(value, float):
                if math.isnan(value):
                    return ""
                if value.is_integer():
                    return str(int(value))
                return f"{value:,.2f}".rstrip("0").rstrip(".")
            return str(value).strip()

        def _parse_numeric_value(self, value: str) -> float:
            normalized = str(value or "").strip().replace(",", "")
            if not normalized:
                return 0.0
            if normalized.startswith("(") and normalized.endswith(")"):
                normalized = f"-{normalized[1:-1]}"
            try:
                return float(normalized)
            except ValueError:
                return 0.0

        def _format_numeric_value(self, value: float) -> str:
            if abs(float(value)) < 1e-9:
                return ""
            return f"{float(value):,.2f}".rstrip("0").rstrip(".")
