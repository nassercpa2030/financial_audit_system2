from __future__ import annotations

from copy import deepcopy
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.engagement_file import EngagementFile


class WorkingAdjustmentImpactsMixin:
    def apply_impacts_to_source_items(self, engagement_file: EngagementFile, source_items: list[dict[str, object]]) -> list[dict[str, object]]:
        impacts = self.collect_approved_impacts(engagement_file)
        if not impacts:
            return source_items
        items = deepcopy(source_items)
        index_by_code: dict[str, dict[str, object]] = {}
        index_by_name: dict[str, dict[str, object]] = {}
        next_index = len(items) + 1
        for item in items:
            code = self._normalized_code(item.get("account_code"))
            name = str(item.get("account_name") or item.get("account_display") or "").strip()
            if code:
                index_by_code[code] = item
            if name:
                index_by_name[name] = item
        for ref in impacts:
            code = self._normalized_code(ref.account_code)
            target = index_by_code.get(code) if code else None
            if target is None and ref.account_name:
                target = index_by_name.get(ref.account_name)
            if target is None:
                target = {
                    "row_uid": f"adj{next_index}",
                    "source_row_number": next_index,
                    "after_row_uid": None,
                    "is_manual": True,
                    "account_display": f"{ref.account_code} - {ref.account_name}".strip(" -"),
                    "account_code": ref.account_code,
                    "account_name": ref.account_name,
                    "opening_debit": 0.0,
                    "opening_credit": 0.0,
                    "period_debit": 0.0,
                    "period_credit": 0.0,
                    "closing_debit": 0.0,
                    "closing_credit": 0.0,
                    "closing_balance": 0.0,
                }
                items.append(target)
                next_index += 1
                if code:
                    index_by_code[code] = target
                if ref.account_name:
                    index_by_name[ref.account_name] = target
            if ref.balance_layer == "opening":
                target["opening_debit"] = float(target.get("opening_debit") or 0.0) + float(ref.debit or 0.0)
                target["opening_credit"] = float(target.get("opening_credit") or 0.0) + float(ref.credit or 0.0)
            else:
                target["period_debit"] = float(target.get("period_debit") or 0.0) + float(ref.debit or 0.0)
                target["period_credit"] = float(target.get("period_credit") or 0.0) + float(ref.credit or 0.0)
            opening_net = float(target.get("opening_debit") or 0.0) - float(target.get("opening_credit") or 0.0)
            period_net = float(target.get("period_debit") or 0.0) - float(target.get("period_credit") or 0.0)
            adjusted_closing = opening_net + period_net
            target["closing_balance"] = adjusted_closing
            target["closing_debit"] = adjusted_closing if adjusted_closing > 0 else 0.0
            target["closing_credit"] = abs(adjusted_closing) if adjusted_closing < 0 else 0.0
        return items
