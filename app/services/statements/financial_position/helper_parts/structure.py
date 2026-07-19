from __future__ import annotations

from typing import Any


class BalanceSheetStructureHelpers:
    def _find_section(self, sections: list[dict[str, Any]], title: str) -> dict[str, Any] | None:
        return next((section for section in sections if section.get("title") == title), None)

    def _find_or_create_section(self, sections: list[dict[str, Any]], title: str) -> dict[str, Any]:
        section = self._find_section(sections, title)
        if section is not None:
            return section
        
        # Clean and validate section title
        cleaned_title = str(title or "").strip()
        if not cleaned_title:
            cleaned_title = "الأصول"
        
        section = {
            "title": cleaned_title,
            "type": "section",
            "groups": [],
            "opening_total": "",
            "closing_total": "",
            "opening_total_value": 0.0,
            "closing_total_value": 0.0,
            "signed_display": cleaned_title == "حقوق الملكية",
        }
        sections.append(section)
        return section

    def _find_or_create_group(self, section: dict[str, Any], title: str, *, signed_display: bool = False) -> dict[str, Any]:
        # Clean and validate group title first
        cleaned_title = str(title or "").strip()
        if not cleaned_title:
            cleaned_title = "بنود أخرى"
        
        group = next((item for item in section.get("groups", []) if item.get("title") == cleaned_title), None)
        if group is not None:
            return group
        
        group = {
            "title": cleaned_title,
            "type": "group",
            "lines": [],
            "opening_total": "",
            "closing_total": "",
            "opening_total_value": 0.0,
            "closing_total_value": 0.0,
            "signed_display": signed_display,
        }
        section.setdefault("groups", []).append(group)
        return group

    def _find_or_create_line(self, group: dict[str, Any], main_title: str, label: str, *, note_ref: str = "") -> dict[str, Any]:
        # Clean and validate line label
        cleaned_label = str(label or "").strip()
        if not cleaned_label:
            cleaned_label = "بند غير مسمى"
        
        line = next((item for item in group.get("lines", []) if item.get("label") == cleaned_label), None)
        if line is not None:
            return line
        line = self._format_line(main_title, cleaned_label, 0.0, 0.0, note_ref)
        group.setdefault("lines", []).append(line)
        return line

    def _apply_delta_to_line(self, line: dict[str, Any], *, opening_delta: float = 0.0, closing_delta: float = 0.0) -> None:
        line["opening_total_value"] = float(line.get("opening_total_value", 0.0)) + float(opening_delta or 0.0)
        line["closing_total_value"] = float(line.get("closing_total_value", 0.0)) + float(closing_delta or 0.0)
        signed = bool(line.get("signed_display", False))
        line["opening_total"] = self.format_amount_for_section(line["opening_total_value"], signed=signed)
        line["closing_total"] = self.format_amount_for_section(line["closing_total_value"], signed=signed)
