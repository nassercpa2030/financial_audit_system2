from __future__ import annotations

from collections import defaultdict
from typing import Any

from ..note_mapping_registry import FINANCIAL_POSITION_NOTES, INCOME_STATEMENT_NOTES, NoteDefinition, NoteGroupDefinition
from .matching import NotesMatchingMixin


class NotesBuilder(NotesMatchingMixin):
    def build(self, standard_model: dict[str, Any] | None, *, fiscal_year_label: str = "", comparative_label: str = "", show_comparative: bool = False) -> dict[str, Any]:
        rows = (standard_model or {}).get("rows", []) if standard_model else []
        buckets = self._index_rows(rows)
        financial_position = [self._build_note(note, buckets) for note in FINANCIAL_POSITION_NOTES]
        income_statement = [self._build_note(note, buckets) for note in INCOME_STATEMENT_NOTES]
        
        # Add dynamic display numbering for visible notes only
        all_notes = financial_position + income_statement
        visible_notes = [note for note in all_notes if note.get("has_rows", False)]
        
        # Create mapping of note key to display number
        display_map = {}
        for idx, note in enumerate(visible_notes, start=1):
            display_map[note["key"]] = idx
        
        # Apply display numbers to all notes
        for note in all_notes:
            if note.get("has_rows", False):
                note["display_note_number"] = display_map.get(note["key"], 0)
        
        return {
            "available": bool(standard_model and standard_model.get("available")),
            "fiscal_year_label": fiscal_year_label,
            "comparative_label": comparative_label,
            "show_comparative": show_comparative,
            "financial_position": financial_position,
            "income_statement": income_statement,
        }

    def _signed_amount_from_side(self, balance: float, side: str) -> float:
        if not side:
            return float(balance or 0.0)
        if side == "مدين":
            return float(balance or 0.0)
        if side == "دائن":
            return -float(balance or 0.0)
        return 0.0

    def _row_opening_amount(self, row: dict[str, Any]) -> float:
        opening_balance = self.to_float(row.get("opening_balance"))
        opening_side = str(row.get("opening_side") or "").strip()
        if abs(opening_balance) > 1e-9 or opening_side:
            return self._signed_amount_from_side(opening_balance, opening_side)
        return self.to_float(row.get("opening_debit")) - self.to_float(row.get("opening_credit"))

    def _row_closing_amount(self, row: dict[str, Any]) -> float:
        closing_balance = self.to_float(row.get("closing_balance"))
        closing_side = str(row.get("closing_side") or "").strip()
        if abs(closing_balance) > 1e-9 or closing_side:
            return self._signed_amount_from_side(closing_balance, closing_side)
        return self.to_float(row.get("closing_debit")) - self.to_float(row.get("closing_credit"))

    def _is_visible_amount_pair(self, opening_value: float, closing_value: float) -> bool:
        return abs(opening_value) > 1e-9 or abs(closing_value) > 1e-9

    def _build_group(self, group: NoteGroupDefinition, indexed_rows: dict[tuple[str, str, str, str], list[dict[str, Any]]]) -> dict[str, Any]:
        rows = self._matching_rows(group, indexed_rows)
        detail_lines = []
        opening_total_value = 0.0
        closing_total_value = 0.0
        for row in sorted(rows, key=lambda item: (str(item.get("account_code") or ""), str(item.get("account_display") or item.get("account_name") or ""))):
            opening_value = self._row_opening_amount(row)
            closing_value = self._row_closing_amount(row)
            if not self._is_visible_amount_pair(opening_value, closing_value):
                continue
            opening_total_value += opening_value
            closing_total_value += closing_value
            detail_lines.append({
                "account_display": row.get("account_display") or row.get("account_name") or "-",
                "account_code": row.get("account_code") or "",
                "opening_amount": self.format_amount(abs(opening_value)),
                "closing_amount": self.format_amount(abs(closing_value)),
                "opening_amount_value": opening_value,
                "closing_amount_value": closing_value,
                "opening_sign": "مدين" if opening_value > 0 else "دائن" if opening_value < 0 else "متعادل",
                "closing_sign": "مدين" if closing_value > 0 else "دائن" if closing_value < 0 else "متعادل",
            })
        return {
            "key": group.key,
            "title": group.title,
            "detail_lines": detail_lines,
            "source_row_count": len(detail_lines),
            "opening_total": self.format_amount(abs(opening_total_value)),
            "closing_total": self.format_amount(abs(closing_total_value)),
            "opening_total_value": opening_total_value,
            "closing_total_value": closing_total_value,
            "has_rows": bool(detail_lines),
        }

    def _build_note(self, note: NoteDefinition, indexed_rows: dict[tuple[str, str, str, str], list[dict[str, Any]]]) -> dict[str, Any]:
        consumed_row_uids: set[str] = set()
        groups = []
        for group in note.groups:
            matched_rows = [row for row in self._matching_rows(group, indexed_rows) if str(row.get("row_uid") or row.get("source_row_number") or id(row)) not in consumed_row_uids]
            temp_index = defaultdict(list)
            for row in matched_rows:
                temp_index[(str(row.get("statement_tab") or ""), str(row.get("main_tab") or ""), str(row.get("sub_tab") or ""), str(row.get("detail_tab") or ""))].append(row)
            built_group = self._build_group(group, temp_index)
            groups.append(built_group)
            for row in matched_rows:
                if built_group["has_rows"]:
                    consumed_row_uids.add(str(row.get("row_uid") or row.get("source_row_number") or id(row)))
        fallback_rows = [row for row in self._matching_rows_for_note_scope(note, indexed_rows) if str(row.get("row_uid") or row.get("source_row_number") or id(row)) not in consumed_row_uids]
        if fallback_rows:
            fallback_buckets: dict[str, list[dict[str, Any]]] = defaultdict(list)
            for row in fallback_rows:
                detail_title = self._normalize_label(str(row.get("detail_tab") or "").strip()) or "بنود أخرى ضمن الإيضاح"
                fallback_buckets[detail_title].append(row)
            for detail_title, detail_rows in fallback_buckets.items():
                temp_index = defaultdict(list)
                for row in detail_rows:
                    temp_index[(str(row.get("statement_tab") or ""), str(row.get("main_tab") or ""), str(row.get("sub_tab") or ""), str(row.get("detail_tab") or ""))].append(row)
                fallback_group = self._build_group(NoteGroupDefinition(key=f"{note.key}-fallback-{detail_title}", title=detail_title), temp_index)
                if fallback_group["has_rows"]:
                    groups.append(fallback_group)

        visible_groups = [group for group in groups if group["has_rows"]]
        opening_total_value = sum(group["opening_total_value"] for group in visible_groups)
        closing_total_value = sum(group["closing_total_value"] for group in visible_groups)
        return {
            "key": note.key,
            "title": note.title,
            "statement_key": note.statement_key,
            "note_number": note.note_number,
            "note_type": note.note_type,
            "description": note.description,
            "groups": groups,
            "source_row_count": sum(group.get("source_row_count", 0) for group in visible_groups),
            "opening_total": self.format_amount(abs(opening_total_value)),
            "closing_total": self.format_amount(abs(closing_total_value)),
            "opening_total_value": opening_total_value,
            "closing_total_value": closing_total_value,
            "has_rows": bool(visible_groups),
        }
