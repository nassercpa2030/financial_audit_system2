from __future__ import annotations

from collections import defaultdict
from typing import Any

from ...note_mapping_registry import lookup_note_number


class BalanceSheetAssemblyMixin:
    def _collect_buckets(self, rows: list[dict[str, Any]]) -> tuple[dict[str, dict[str, dict[str, dict[str, float]]]], dict[tuple[str, str, str, str], str]]:
        buckets: dict[str, dict[str, dict[str, dict[str, float]]]] = defaultdict(lambda: defaultdict(lambda: defaultdict(lambda: {"opening": 0.0, "closing": 0.0})))
        note_refs: dict[tuple[str, str, str, str], str] = {}
        for row in rows:
            if str(row.get("statement_tab") or "").strip() != "المركز المالي":
                continue
            main_title = self._normalize_main(str(row.get("main_tab") or "غير مبوب").strip() or "غير مبوب")
            sub_title = str(row.get("sub_tab") or "غير محدد").strip() or "غير محدد"
            detail_title = str(row.get("detail_tab") or sub_title).strip() or sub_title
            opening_value, closing_value = self._row_amounts(row)
            opening_value = self._normalize_presentation_value(main_title, opening_value)
            closing_value = self._normalize_presentation_value(main_title, closing_value)
            buckets[main_title][sub_title][detail_title]["opening"] += opening_value
            buckets[main_title][sub_title][detail_title]["closing"] += closing_value
            note_refs[("المركز المالي", main_title, sub_title, detail_title)] = lookup_note_number("المركز المالي", main_title, sub_title, detail_title)
        return buckets, note_refs

    def _build_base_sections(
        self,
        buckets: dict[str, dict[str, dict[str, dict[str, float]]]],
        note_refs: dict[tuple[str, str, str, str], str],
    ) -> list[dict[str, Any]]:
        base_sections: list[dict[str, Any]] = []
        for main_title in self.MAIN_ORDER:
            if main_title not in buckets:
                continue
            groups = []
            sub_titles = list(buckets[main_title].keys())
            ordered_subs = [title for title in self.SUB_ORDERS.get(main_title, []) if title in sub_titles] + sorted([title for title in sub_titles if title not in self.SUB_ORDERS.get(main_title, [])])
            for sub_title in ordered_subs:
                lines = []
                for detail_title in sorted(buckets[main_title][sub_title].keys()):
                    amounts = buckets[main_title][sub_title][detail_title]
                    opening_value = amounts["opening"]
                    closing_value = amounts["closing"]
                    if abs(opening_value) < 1e-9 and abs(closing_value) < 1e-9:
                        continue
                    lines.append(
                        self._format_line(
                            main_title,
                            detail_title,
                            opening_value,
                            closing_value,
                            note_refs.get(("المركز المالي", main_title, sub_title, detail_title), ""),
                        )
                    )
                if not lines:
                    continue
                groups.append({
                    "title": sub_title,
                    "type": "group",
                    "lines": lines,
                    "opening_total": "",
                    "closing_total": "",
                    "opening_total_value": 0.0,
                    "closing_total_value": 0.0,
                    "signed_display": main_title == "حقوق الملكية",
                })
            if not groups:
                continue
            base_sections.append({
                "title": main_title,
                "type": "section",
                "groups": groups,
                "opening_total": "",
                "closing_total": "",
                "opening_total_value": 0.0,
                "closing_total_value": 0.0,
                "signed_display": main_title == "حقوق الملكية",
            })
        return base_sections
