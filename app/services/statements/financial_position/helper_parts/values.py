from __future__ import annotations

from typing import Any


class BalanceSheetValueHelpers:
    def _normalize_main(self, title: str) -> str:
        cleaned = " ".join(str(title or "").split())
        return self.MAIN_ALIASES.get(cleaned, cleaned)

    def _signed_amount_from_side(self, balance: float, side: str) -> float:
        if side == "مدين":
            return float(balance or 0.0)
        if side == "دائن":
            return -float(balance or 0.0)
        return 0.0

    def _row_amounts(self, row: dict[str, Any]) -> tuple[float, float]:
        opening_side = str(row.get("opening_side") or "").strip()
        closing_side = str(row.get("closing_side") or "").strip()
        opening_balance = self.to_float(row.get("opening_balance"))
        closing_balance = self.to_float(row.get("closing_balance"))
        opening_value = (
            self._signed_amount_from_side(opening_balance, opening_side)
            if abs(opening_balance) > 1e-9 or opening_side
            else self.to_float(row.get("opening_debit")) - self.to_float(row.get("opening_credit"))
        )
        closing_value = (
            self._signed_amount_from_side(closing_balance, closing_side)
            if abs(closing_balance) > 1e-9 or closing_side
            else self.to_float(row.get("closing_debit")) - self.to_float(row.get("closing_credit"))
        )
        return opening_value, closing_value

    def _display_signed(self, main_title: str, line_label: str) -> bool:
        return any(token in str(line_label or "") for token in ["أرباح", "خسائر"])

    def _normalize_presentation_value(self, main_title: str, value: float) -> float:
        numeric = float(value or 0.0)
        if main_title in {"الخصوم", "حقوق الملكية"}:
            return -numeric
        return numeric

    def _format_line(self, main_title: str, label: str, opening_value: float, closing_value: float, note_ref: str = "") -> dict[str, Any]:
        signed = self._display_signed(main_title, label)
        return {
            "type": "line",
            "label": label,
            "note_ref": note_ref,
            "opening_total": self.format_amount_for_section(opening_value, signed=signed),
            "closing_total": self.format_amount_for_section(closing_value, signed=signed),
            "opening_total_value": opening_value,
            "closing_total_value": closing_value,
            "signed_display": signed,
        }
