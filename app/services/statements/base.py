from __future__ import annotations

from typing import Any


class StatementFormattingMixin:
    @staticmethod
    def to_float(value: Any) -> float:
        try:
            return float(value or 0.0)
        except (TypeError, ValueError):
            return 0.0

    @staticmethod
    def format_amount(value: float) -> str:
        if abs(float(value)) < 1e-9:
            return ""
        return f"{abs(float(value)):,.2f}".rstrip("0").rstrip(".")

    @staticmethod
    def format_signed_amount(value: float) -> str:
        numeric = float(value or 0.0)
        if abs(numeric) < 1e-9:
            return ""
        return f"{numeric:,.2f}".rstrip("0").rstrip(".")

    @staticmethod
    def format_amount_for_section(value: float, *, signed: bool = False) -> str:
        if signed:
            return StatementFormattingMixin.format_signed_amount(value)
        return StatementFormattingMixin.format_amount(value)
