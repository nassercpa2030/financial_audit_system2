from __future__ import annotations

from collections import defaultdict
from typing import Any

from ..base import StatementFormattingMixin
from ..note_mapping_registry import NoteDefinition, NoteGroupDefinition


class NotesMatchingMixin(StatementFormattingMixin):
    CANONICAL_ALIASES = {
        "الموجودات": "الأصول",
        "المطلوبات": "الخصوم",
        "المركز المالى": "المركز المالي",
        "الربح أو الخسارة": "قائمة الدخل",
        "النقدية وما في حكمها": "النقد وما في حكمه",
        "الموجودات المتداولة": "متداولة",
        "الموجودات غير المتداولة": "غير متداولة",
        "الخصوم المتداولة": "متداولة",
        "الخصوم غير المتداولة": "غير متداولة",
    }

    def _normalize_label(self, value: str) -> str:
        cleaned = " ".join(str(value or "").strip().split())
        return self.CANONICAL_ALIASES.get(cleaned, cleaned)

    def _value_matches_options(self, actual: str, options: tuple[str, ...]) -> bool:
        actual_normalized = self._normalize_label(actual)
        if not options:
            return True
        for option in options:
            expected = self._normalize_label(option)
            if actual_normalized == expected:
                return True
            if expected and expected in actual_normalized:
                return True
            if actual_normalized and actual_normalized in expected:
                return True
        return False

    def _index_rows(self, rows: list[dict[str, Any]]) -> dict[tuple[str, str, str, str], list[dict[str, Any]]]:
        buckets: dict[tuple[str, str, str, str], list[dict[str, Any]]] = defaultdict(list)
        for row in rows:
            key = (
                str(row.get("statement_tab") or ""),
                str(row.get("main_tab") or ""),
                str(row.get("sub_tab") or ""),
                str(row.get("detail_tab") or ""),
            )
            buckets[key].append(row)
        return buckets

    def _row_matches_group(self, row: dict[str, Any], group: NoteGroupDefinition) -> bool:
        if group.statement_name and not self._value_matches_options(str(row.get("statement_tab") or ""), (group.statement_name,)):
            return False
        if group.main_tabs and not self._value_matches_options(str(row.get("main_tab") or ""), group.main_tabs):
            return False
        if group.sub_tabs and not self._value_matches_options(str(row.get("sub_tab") or ""), group.sub_tabs):
            return False
        if group.detail_tabs and not self._value_matches_options(str(row.get("detail_tab") or ""), group.detail_tabs):
            return False
        if group.account_keywords:
            account_display = self._normalize_label(str(row.get("account_display") or row.get("account_name") or "")).lower()
            return any(keyword.strip().lower() in account_display for keyword in group.account_keywords if keyword.strip())
        return True

    def _matching_rows(self, group: NoteGroupDefinition, indexed_rows: dict[tuple[str, str, str, str], list[dict[str, Any]]]) -> list[dict[str, Any]]:
        matches: list[dict[str, Any]] = []
        for _key, rows in indexed_rows.items():
            for row in rows:
                if self._row_matches_group(row, group):
                    matches.append(row)
        return matches

    def _matching_rows_for_note_scope(self, note: NoteDefinition, indexed_rows: dict[tuple[str, str, str, str], list[dict[str, Any]]]) -> list[dict[str, Any]]:
        statement_names = tuple({group.statement_name for group in note.groups if group.statement_name})
        main_tabs = tuple({value for group in note.groups for value in group.main_tabs if value})
        sub_tabs = tuple({value for group in note.groups for value in group.sub_tabs if value})
        detail_tabs = tuple({value for group in note.groups for value in group.detail_tabs if value})

        results: list[dict[str, Any]] = []
        for _key, rows in indexed_rows.items():
            for row in rows:
                if statement_names and not self._value_matches_options(str(row.get("statement_tab") or ""), statement_names):
                    continue
                if main_tabs and not self._value_matches_options(str(row.get("main_tab") or ""), main_tabs):
                    continue
                if sub_tabs and not self._value_matches_options(str(row.get("sub_tab") or ""), sub_tabs):
                    continue
                if detail_tabs and not self._value_matches_options(str(row.get("detail_tab") or ""), detail_tabs):
                    continue
                results.append(row)
        return results
