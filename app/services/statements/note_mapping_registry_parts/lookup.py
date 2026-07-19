from __future__ import annotations

from .financial_position_notes import FINANCIAL_POSITION_NOTES
from .income_statement_notes import INCOME_STATEMENT_NOTES


def lookup_note_number(statement_name: str, main_tab: str, sub_tab: str, detail_tab: str) -> str:
    actual = (statement_name or "").strip()
    main = (main_tab or "").strip()
    sub = (sub_tab or "").strip()
    detail = (detail_tab or "").strip()
    for note in (*FINANCIAL_POSITION_NOTES, *INCOME_STATEMENT_NOTES):
        for group in note.groups:
            if group.statement_name and group.statement_name != actual:
                continue
            if group.main_tabs and main not in group.main_tabs:
                continue
            if group.sub_tabs and sub not in group.sub_tabs:
                continue
            if group.detail_tabs and detail not in group.detail_tabs:
                continue
            return str(note.note_number)
    return ""
