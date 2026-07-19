from __future__ import annotations

from typing import Any


class ODTTableRenderMixin:
    def _render_balance_sheet_table(self, workspace: dict[str, Any]) -> str:
        balance_sheet = workspace.get("balance_sheet", {})
        notes_payload = workspace.get("notes_payload", {})
        show_comparative = bool(notes_payload.get("show_comparative"))
        headers = ["البيان", "إيضاح", notes_payload.get("fiscal_year_label") or "الفترة الحالية"]
        if show_comparative:
            headers.append(notes_payload.get("comparative_label") or "مقارن")
        rows: list[dict[str, Any]] = []
        for section in balance_sheet.get("sections", []):
            section_cells = [section.get("title") or "", "", self._display(section.get("closing_total"))]
            if show_comparative:
                section_cells.append(self._display(section.get("opening_total")))
            rows.append({"cells": section_cells, "style": "TableSectionCell", "numeric_cells": {2, 3} if show_comparative else {2}})
            for group in section.get("groups", []):
                rows.append({
                    "cells": [group.get("title") or "", "", ""] + ([""] if show_comparative else []),
                    "style": "TableSubsectionCell",
                    "numeric_cells": set(),
                })
                for line in group.get("lines", []):
                    line_cells = [line.get("label") or "", self._display(line.get("note_ref")), self._display(line.get("closing_total"))]
                    if show_comparative:
                        line_cells.append(self._display(line.get("opening_total")))
                    rows.append({"cells": line_cells, "style": "TableCell", "numeric_cells": {2, 3} if show_comparative else {2}})
                group_cells = [f'إجمالي {group.get("title") or ""}', "", self._display(group.get("closing_total"))]
                if show_comparative:
                    group_cells.append(self._display(group.get("opening_total")))
                rows.append({"cells": group_cells, "style": "TableSubsectionCell", "numeric_cells": {2, 3} if show_comparative else {2}})
            total_cells = [f'إجمالي {section.get("title") or ""}', "", self._display(section.get("closing_total"))]
            if show_comparative:
                total_cells.append(self._display(section.get("opening_total")))
            rows.append({"cells": total_cells, "style": "TableTotalCell", "numeric_cells": {2, 3} if show_comparative else {2}})
        final_cells = [
            "إجمالي الخصوم وحقوق الملكية",
            "",
            self._display(balance_sheet.get("summary", {}).get("liabilities_and_equity_total")),
        ]
        if show_comparative:
            final_cells.append(self._display(balance_sheet.get("summary", {}).get("opening_liabilities_and_equity_total")))
        rows.append({"cells": final_cells, "style": "TableTotalCell", "numeric_cells": {2, 3} if show_comparative else {2}})
        return self._table("BalanceSheet", headers, rows)

    def _render_income_statement_table(self, workspace: dict[str, Any]) -> str:
        income_statement = workspace.get("income_statement", {})
        notes_payload = workspace.get("notes_payload", {})
        show_comparative = bool(notes_payload.get("show_comparative"))
        headers = ["البيان", "إيضاح", notes_payload.get("fiscal_year_label") or "الفترة الحالية"]
        if show_comparative:
            headers.append(notes_payload.get("comparative_label") or "مقارن")
        rows: list[dict[str, Any]] = []
        for row in income_statement.get("rows", []):
            cell_values = [row.get("label") or "", self._display(row.get("note_ref")), self._display(row.get("closing_amount"))]
            if show_comparative:
                cell_values.append(self._display(row.get("opening_amount")))
            style_name = "TableCell"
            if row.get("type") == "section":
                style_name = "TableSectionCell"
                cell_values = [row.get("label") or "", "", ""] + ([""] if show_comparative else [])
            elif row.get("type") == "subsection":
                style_name = "TableSubsectionCell"
                cell_values = [row.get("label") or "", "", ""] + ([""] if show_comparative else [])
            elif row.get("type") == "total":
                style_name = "TableTotalCell" if not str(row.get("label") or "").startswith("إجمالي ") else "TableSubsectionCell"
            rows.append({"cells": cell_values, "style": style_name, "numeric_cells": {2, 3} if show_comparative else {2}})
        return self._table("IncomeStatement", headers, rows)

    def _render_key_value_table(self, name: str, title: str, rows_payload: list[dict[str, Any]]) -> str:
        headers = ["البند", "القيمة"]
        rows = [{"cells": [row.get("label") or "", self._display(row.get("amount"))], "style": "TableTotalCell" if row.get("emphasis") == "main" else "TableCell", "numeric_cells": {1}} for row in rows_payload]
        return self._p(title, "PHeading2") + self._table(name, headers, rows)

    def _render_simple_statement_table(self, title: str, section_payload: dict[str, Any], *, amount_key: str = "amount") -> str:
        headers = ["البند", "القيمة"]
        rows: list[dict[str, Any]] = []
        for section in section_payload.get("sections", []):
            rows.append({"cells": [section.get("title") or "", section.get("total") or ""], "style": "TableSectionCell", "numeric_cells": {1}})
            for line in section.get("lines", []):
                rows.append({"cells": [line.get("label") or "", line.get(amount_key) or ""], "style": "TableCell", "numeric_cells": {1}})
        return self._p(title, "PHeading2") + self._table(title, headers, rows)
