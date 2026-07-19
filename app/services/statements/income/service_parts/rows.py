from __future__ import annotations

from typing import Any

from ...note_mapping_registry import lookup_note_number


class IncomeStatementRowMixin:
    def _build_detail_lines(self, category_key: str, subsection_label: str, classified: dict[str, dict[str, dict[str, Any]]]) -> tuple[list[dict[str, Any]], float, float]:
        detail_lines: list[dict[str, Any]] = []
        subtotal_opening = 0.0
        subtotal_closing = 0.0
        for detail_title, payload in sorted(classified.get(category_key, {}).items(), key=lambda item: item[0]):
            if payload.get("sub") != subsection_label:
                continue
            opening_value = self.to_float(payload.get("opening"))
            closing_value = self.to_float(payload.get("closing"))
            if abs(opening_value) < 1e-9 and abs(closing_value) < 1e-9:
                continue
            subtotal_opening += opening_value
            subtotal_closing += closing_value
            detail_lines.append(
                {
                    "type": "line",
                    "label": detail_title,
                    "note_ref": lookup_note_number("قائمة الدخل", payload.get("main", ""), subsection_label, detail_title),
                    "opening_value": opening_value,
                    "closing_value": closing_value,
                    "opening_amount": self.format_amount(opening_value),
                    "closing_amount": self.format_amount(closing_value),
                }
            )
        return detail_lines, subtotal_opening, subtotal_closing

    def _append_total(self, rows: list[dict[str, Any]], label: str, opening_value: float, closing_value: float) -> None:
        if abs(opening_value) < 1e-9 and abs(closing_value) < 1e-9:
            return
        rows.append(
            {
                "type": "total",
                "label": label,
                "note_ref": "",
                "opening_value": opening_value,
                "closing_value": closing_value,
                "opening_amount": self.format_signed_amount(opening_value),
                "closing_amount": self.format_signed_amount(closing_value),
            }
        )

    def _append_subsection(self, rows: list[dict[str, Any]], category_key: str, subsection_label: str, classified: dict[str, dict[str, dict[str, Any]]], bucket_totals: dict[str, dict[str, float]]) -> None:
        detail_lines, subtotal_opening, subtotal_closing = self._build_detail_lines(category_key, subsection_label, classified)
        if not detail_lines:
            return
        rows.append({"type": "subsection", "label": subsection_label})
        rows.extend(detail_lines)
        self._append_total(rows, f"إجمالي {subsection_label}", subtotal_opening, subtotal_closing)
        bucket_key = f"{category_key}:{subsection_label}"
        bucket_totals[bucket_key]["opening"] = subtotal_opening
        bucket_totals[bucket_key]["closing"] = subtotal_closing
