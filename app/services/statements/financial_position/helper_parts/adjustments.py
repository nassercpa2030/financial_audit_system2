from __future__ import annotations

from ...note_mapping_registry import lookup_note_number


class BalanceSheetAdjustmentHelpers:
    def _inject_retained_earnings(self, sections: list[dict[str, object]], amount: float) -> bool:
        if abs(float(amount or 0.0)) < 1e-9:
            return False
        equity_section = self._find_or_create_section(sections, "حقوق الملكية")
        retained_group = self._find_or_create_group(equity_section, self.RETAINED_GROUP_TITLE, signed_display=True)
        retained_line = self._find_or_create_line(retained_group, "حقوق الملكية", self.RETAINED_LINE_LABEL)
        self._apply_delta_to_line(retained_line, closing_delta=amount)
        return True

    def _has_tax_liability_line(self, sections: list[dict[str, object]]) -> bool:
        liabilities_section = self._find_section(sections, "الخصوم")
        if liabilities_section is None:
            return False
        for group in liabilities_section.get("groups", []):
            for line in group.get("lines", []):
                if str(line.get("label") or "").strip() == self.TAX_DETAIL_LABEL:
                    return True
        return False

    def _inject_tax_liability(self, sections: list[dict[str, object]], amount: float) -> bool:
        if abs(float(amount or 0.0)) < 1e-9:
            return False
        liabilities_section = self._find_or_create_section(sections, "الخصوم")
        liabilities_group = self._find_or_create_group(liabilities_section, "متداولة", signed_display=False)
        tax_line = self._find_or_create_line(
            liabilities_group,
            "الخصوم",
            self.TAX_DETAIL_LABEL,
            note_ref=lookup_note_number("المركز المالي", "الخصوم", "متداولة", self.TAX_DETAIL_LABEL),
        )
        self._apply_delta_to_line(tax_line, closing_delta=abs(amount))
        return True

    def _collapse_retained_earnings_group(self, sections: list[dict[str, object]]) -> None:
        equity_section = self._find_section(sections, "حقوق الملكية")
        if equity_section is None:
            return
        retained_group = next((group for group in equity_section.get("groups", []) if group.get("title") == self.RETAINED_GROUP_TITLE), None)
        if retained_group is None:
            return
        opening_value = sum(self.to_float(line.get("opening_total_value")) for line in retained_group.get("lines", []))
        closing_value = sum(self.to_float(line.get("closing_total_value")) for line in retained_group.get("lines", []))
        if abs(opening_value) < 1e-9 and abs(closing_value) < 1e-9:
            retained_group["lines"] = []
            return
        note_ref = next((str(line.get("note_ref") or "").strip() for line in retained_group.get("lines", []) if str(line.get("note_ref") or "").strip()), "")
        retained_group["lines"] = [
            self._format_line("حقوق الملكية", self.RETAINED_LINE_LABEL, opening_value, closing_value, note_ref)
        ]
