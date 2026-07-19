from __future__ import annotations

from collections import defaultdict
from typing import Any

from .columns import EquityColumnMixin


class EquitySourceCollectionMixin(EquityColumnMixin):
    def _source_amounts(self, row: dict[str, Any]) -> tuple[float, float]:
        opening_side = str(row.get("opening_side") or "").strip()
        closing_side = str(row.get("closing_side") or "").strip()
        opening_balance = self.to_float(row.get("opening_balance"))
        closing_balance = self.to_float(row.get("closing_balance"))
        if not opening_side and abs(opening_balance) < 1e-9:
            opening_value = self.to_float(row.get("opening_debit")) - self.to_float(row.get("opening_credit"))
        else:
            opening_value = opening_balance if opening_side == "مدين" else -opening_balance if opening_side == "دائن" else opening_balance
        if not closing_side and abs(closing_balance) < 1e-9:
            closing_value = self.to_float(row.get("closing_debit")) - self.to_float(row.get("closing_credit"))
        else:
            closing_value = closing_balance if closing_side == "مدين" else -closing_balance if closing_side == "دائن" else closing_balance
        return opening_value, closing_value

    def _collect_opening(self, rows: list[dict[str, Any]]) -> dict[str, float]:
        opening = defaultdict(float)
        for row in rows:
            if str(row.get("statement_tab") or "").strip() != "المركز المالي":
                continue
            if str(row.get("main_tab") or "").strip() != "حقوق الملكية":
                continue
            pool = " | ".join(str(row.get(key) or "") for key in ("sub_tab", "detail_tab", "account_name", "account_display"))
            column_key = self._classify_column(pool)
            opening_value, _closing_value = self._source_amounts(row)
            opening[column_key] += self._display_value(column_key, opening_value)
        return opening

    def _collect_closing_from_balance_sheet(self, balance_sheet: dict[str, Any]) -> dict[str, float]:
        closing = defaultdict(float)
        equity_section = next((section for section in balance_sheet.get("sections", []) if section.get("title") == "حقوق الملكية"), None)
        if equity_section is None:
            return closing
        for group in equity_section.get("groups", []):
            group_key = self._classify_column(group.get("title") or "")
            if group.get("lines"):
                for line in group.get("lines", []):
                    line_key = self._classify_column(" | ".join([group.get("title") or "", line.get("label") or ""]))
                    amount = self.to_float(line.get("closing_total_value"))
                    if abs(amount) < 1e-9:
                        amount = self.to_float(line.get("closing_total"))
                    closing[line_key] += amount
            else:
                amount = self.to_float(group.get("closing_total_value"))
                closing[group_key] += amount
        return closing
