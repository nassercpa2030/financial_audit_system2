from __future__ import annotations

from typing import Any


class ODTNotesRenderMixin:
    def _render_notes_block(self, notes_list: list[dict[str, Any]], title: str, notes_payload: dict[str, Any]) -> str:
        show_comparative = bool(notes_payload.get("show_comparative"))
        headers = ["الحساب", notes_payload.get("fiscal_year_label") or "الفترة الحالية"]
        if show_comparative:
            headers.append(notes_payload.get("comparative_label") or "مقارن")
        pieces = [self._page_break(), self._p(title, "PHeading1")]
        if not notes_list:
            pieces.append(self._p("لا توجد بيانات مبوبة لهذا القسم بعد.", "PMuted"))
            return "".join(pieces)
        for note in notes_list:
            pieces.append(self._p(f'({note.get("note_number")}) {note.get("title")}', "PHeading2"))
            if note.get("description"):
                pieces.append(self._p(note.get("description"), "PMuted"))
            visible_groups = [group for group in note.get("groups", []) if group.get("has_rows")]
            if not visible_groups:
                pieces.append(self._p("لا توجد حسابات مبوبة لهذا الإيضاح حتى الآن.", "PMuted"))
                continue
            for group in visible_groups:
                pieces.append(self._p(group.get("title") or "", "PHeading3"))
                rows: list[dict[str, Any]] = []
                for line in group.get("detail_lines", []):
                    cells = [line.get("account_display") or "", self._display(line.get("closing_amount"))]
                    if show_comparative:
                        cells.append(self._display(line.get("opening_amount")))
                    rows.append({"cells": cells, "style": "TableCell", "numeric_cells": {1, 2} if show_comparative else {1}})
                total_cells = [f'إجمالي {group.get("title") or ""}', self._display(group.get("closing_total"))]
                if show_comparative:
                    total_cells.append(self._display(group.get("opening_total")))
                rows.append({"cells": total_cells, "style": "TableTotalCell", "numeric_cells": {1, 2} if show_comparative else {1}})
                pieces.append(self._table(f'Note_{note.get("key")}_{group.get("key")}', headers, rows))
            pieces.append(self._p(f'إجمالي الإيضاح: {self._display(note.get("closing_total"))}', "PBodyStrong"))
        return "".join(pieces)
