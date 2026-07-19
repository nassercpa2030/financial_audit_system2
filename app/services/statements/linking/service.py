from __future__ import annotations

from typing import Any

from ..base import StatementFormattingMixin


class StatementLinkingService(StatementFormattingMixin):
    def _collect_balance_lines(self, balance_sheet: dict[str, Any]) -> list[dict[str, Any]]:
        collected: list[dict[str, Any]] = []
        for section in balance_sheet.get("sections", []):
            for group in section.get("groups", []):
                for line in group.get("lines", []):
                    note_ref = str(line.get("note_ref") or "").strip()
                    if not note_ref:
                        continue
                    collected.append(
                        {
                            "statement": "balance-sheet",
                            "section_title": section.get("title") or "",
                            "group_title": group.get("title") or "",
                            "line_label": line.get("label") or "",
                            "note_ref": note_ref,
                            "closing_value": self.to_float(line.get("closing_value") or line.get("closing_total_value")),
                            "opening_value": self.to_float(line.get("opening_value") or line.get("opening_total_value")),
                        }
                    )
        return collected

    def _collect_income_lines(self, income_statement: dict[str, Any]) -> list[dict[str, Any]]:
        collected: list[dict[str, Any]] = []
        current_section = ""
        current_subsection = ""
        for row in income_statement.get("rows", []):
            row_type = str(row.get("type") or "")
            if row_type == "section":
                current_section = str(row.get("label") or "")
                current_subsection = ""
                continue
            if row_type == "subsection":
                current_subsection = str(row.get("label") or "")
                continue
            if row_type != "line":
                continue
            note_ref = str(row.get("note_ref") or "").strip()
            if not note_ref:
                continue
            collected.append(
                {
                    "statement": "income-statement",
                    "section_title": current_section,
                    "group_title": current_subsection,
                    "line_label": row.get("label") or "",
                    "note_ref": note_ref,
                    "closing_value": self.to_float(row.get("closing_value")),
                    "opening_value": self.to_float(row.get("opening_value")),
                }
            )
        return collected

    def _build_note_link(self, note: dict[str, Any], statement_key: str, statement_lines: list[dict[str, Any]]) -> dict[str, Any]:
        note_ref = str(note.get("note_number") or "")
        linked_lines = [line for line in statement_lines if line.get("note_ref") == note_ref]
        note_total_value = abs(self.to_float(note.get("closing_total_value")))
        statement_total_value = sum(abs(self.to_float(line.get("closing_value"))) for line in linked_lines)
        source_rows = sum(len(group.get("detail_lines") or []) for group in note.get("groups", []))
        difference_value = statement_total_value - note_total_value

        if not note.get("has_rows"):
            status = "empty"
        elif not linked_lines:
            status = "missing_statement_link"
        elif abs(difference_value) <= 0.01:
            status = "matched"
        else:
            status = "mismatch"

        return {
            "note_key": note.get("key") or "",
            "note_title": note.get("title") or "",
            "note_number": note_ref,
            "statement_key": statement_key,
            "source_row_count": source_rows,
            "note_total": self.format_amount(note_total_value),
            "statement_total": self.format_amount(statement_total_value),
            "difference": self.format_signed_amount(difference_value),
            "note_total_value": note_total_value,
            "statement_total_value": statement_total_value,
            "difference_value": difference_value,
            "linked_line_count": len(linked_lines),
            "status": status,
            "linked_lines": linked_lines,
        }

    def _build_orphan_summary(self, statement_lines: list[dict[str, Any]], linked_note_refs: set[str]) -> list[dict[str, Any]]:
        orphans: list[dict[str, Any]] = []
        for line in statement_lines:
            note_ref = str(line.get("note_ref") or "")
            if not note_ref or note_ref in linked_note_refs:
                continue
            orphans.append(line)
        return orphans

    def build(
        self,
        *,
        notes_payload: dict[str, Any],
        balance_sheet: dict[str, Any],
        income_statement: dict[str, Any],
    ) -> dict[str, Any]:
        balance_lines = self._collect_balance_lines(balance_sheet)
        income_lines = self._collect_income_lines(income_statement)

        financial_position_links = [
            self._build_note_link(note, "balance-sheet", balance_lines)
            for note in notes_payload.get("financial_position", [])
        ]
        income_statement_links = [
            self._build_note_link(note, "income-statement", income_lines)
            for note in notes_payload.get("income_statement", [])
        ]

        linked_note_refs = {
            str(link.get("note_number") or "")
            for link in (*financial_position_links, *income_statement_links)
            if link.get("status") != "empty"
        }
        all_lines = [*balance_lines, *income_lines]
        orphaned_statement_lines = self._build_orphan_summary(all_lines, linked_note_refs)

        mismatches = [link for link in (*financial_position_links, *income_statement_links) if link.get("status") == "mismatch"]
        missing_links = [link for link in (*financial_position_links, *income_statement_links) if link.get("status") == "missing_statement_link"]
        matched = [link for link in (*financial_position_links, *income_statement_links) if link.get("status") == "matched"]
        empty_notes = [link for link in (*financial_position_links, *income_statement_links) if link.get("status") == "empty"]

        status = "matched"
        if mismatches or missing_links:
            status = "needs-review"
        elif matched:
            status = "matched"
        elif empty_notes:
            status = "partial"

        return {
            "status": status,
            "financial_position": financial_position_links,
            "income_statement": income_statement_links,
            "financial_position_map": {link["note_key"]: link for link in financial_position_links},
            "income_statement_map": {link["note_key"]: link for link in income_statement_links},
            "orphaned_statement_lines": orphaned_statement_lines,
            "summary": {
                "matched_count": len(matched),
                "mismatch_count": len(mismatches),
                "missing_link_count": len(missing_links),
                "empty_note_count": len(empty_notes),
                "orphaned_line_count": len(orphaned_statement_lines),
                "total_notes": len(financial_position_links) + len(income_statement_links),
            },
        }
