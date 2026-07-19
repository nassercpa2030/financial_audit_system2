from __future__ import annotations

from ..helpers import BalanceSheetBuilderHelpers


class BalanceSheetRecalculationMixin(BalanceSheetBuilderHelpers):
    def _recalculate_sections(self, sections: list[dict]) -> list[dict]:
        ordered_sections = [section for section in sections if section.get("groups")]
        for section in ordered_sections:
            section_signed = section.get("title") == "حقوق الملكية"
            cleaned_groups = []
            for group in section.get("groups", []):
                group["lines"] = [
                    line
                    for line in group.get("lines", [])
                    if abs(self.to_float(line.get("opening_total_value"))) > 1e-9 or abs(self.to_float(line.get("closing_total_value"))) > 1e-9
                ]
                if not group["lines"]:
                    continue
                group["opening_total_value"] = sum(self.to_float(line.get("opening_total_value")) for line in group["lines"])
                group["closing_total_value"] = sum(self.to_float(line.get("closing_total_value")) for line in group["lines"])
                group["opening_total"] = self.format_amount_for_section(group["opening_total_value"], signed=bool(group.get("signed_display", False)))
                group["closing_total"] = self.format_amount_for_section(group["closing_total_value"], signed=bool(group.get("signed_display", False)))
                cleaned_groups.append(group)
            cleaned_groups.sort(
                key=lambda item: (
                    self.SUB_ORDERS.get(section["title"], []).index(item["title"]) if item["title"] in self.SUB_ORDERS.get(section["title"], []) else 99,
                    item["title"],
                )
            )
            section["groups"] = cleaned_groups
            section["opening_total_value"] = sum(self.to_float(group.get("opening_total_value")) for group in cleaned_groups)
            section["closing_total_value"] = sum(self.to_float(group.get("closing_total_value")) for group in cleaned_groups)
            section["opening_total"] = self.format_amount_for_section(section["opening_total_value"], signed=section_signed)
            section["closing_total"] = self.format_amount_for_section(section["closing_total_value"], signed=section_signed)
            section["signed_display"] = section_signed
        ordered_sections = [section for section in ordered_sections if section.get("groups")]
        ordered_sections.sort(key=lambda item: self.MAIN_ORDER.index(item["title"]) if item["title"] in self.MAIN_ORDER else 99)
        return ordered_sections
