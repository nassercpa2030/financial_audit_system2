from __future__ import annotations

from typing import Any


class TrialBalanceValidationService:
    def __init__(self, *, tolerance: float = 0.000001) -> None:
        self.tolerance = float(tolerance)

    def _difference_direction(self, difference: float) -> tuple[str, str]:
        if abs(difference) <= self.tolerance:
            return "balanced", "متعادل"
        if difference > 0:
            return "debit_larger", "المدين أكبر"
        return "credit_larger", "الدائن أكبر"

    def _build_difference_payload(self, *, left_value: float, right_value: float, label: str, direction_mode: str = "pair") -> dict[str, Any]:
        difference = float(left_value or 0.0) - float(right_value or 0.0)
        status, larger_side = self._difference_direction(difference)
        if status == "balanced":
            summary_label = f"{label} متوازن"
            direction_label = "لا يوجد فرق"
        else:
            summary_label = f"يوجد فرق في {label}"
            direction_label = f"{larger_side} بـ {abs(difference):g}"
        payload = {
            "status": status,
            "label": summary_label,
            "direction_label": direction_label,
            "larger_side_label": larger_side,
            "difference_value": abs(difference),
            "difference": f"{abs(difference):g}",
            "left_value": f"{left_value:g}",
            "right_value": f"{right_value:g}",
        }
        if direction_mode == "net_equation":
            payload["equation"] = f"{left_value:g} + {0:g}"
        return payload

    def validate_rows(self, rows: list[dict[str, Any]]) -> dict[str, Any]:
        invalid_rows: list[dict[str, Any]] = []
        totals = {
            "opening_net": 0.0,
            "period_net": 0.0,
            "closing_net": 0.0,
        }
        for index, row in enumerate(rows or [], start=1):
            opening_net = float(row.get("opening_debit") or 0.0) - float(row.get("opening_credit") or 0.0)
            period_net = float(row.get("period_debit") or 0.0) - float(row.get("period_credit") or 0.0)
            closing_net = float(row.get("closing_debit") or 0.0) - float(row.get("closing_credit") or 0.0)
            expected_closing = opening_net + period_net
            difference = expected_closing - closing_net
            totals["opening_net"] += opening_net
            totals["period_net"] += period_net
            totals["closing_net"] += closing_net
            if abs(difference) <= self.tolerance:
                continue
            status, larger_side = self._difference_direction(difference)
            invalid_rows.append({
                "row_uid": str(row.get("row_uid") or f"r{index}"),
                "source_row_number": row.get("source_row_number") or index,
                "account_display": row.get("account_display") or row.get("account_name") or row.get("account_code") or "—",
                "account_code": row.get("account_code") or "",
                "account_name": row.get("account_name") or "",
                "opening_net": opening_net,
                "period_net": period_net,
                "expected_closing_net": expected_closing,
                "closing_net": closing_net,
                "difference_value": abs(difference),
                "difference": f"{abs(difference):g}",
                "direction": status,
                "direction_label": f"{larger_side} بـ {abs(difference):g}",
                "larger_side_label": larger_side,
            })
        total_expected = totals["opening_net"] + totals["period_net"]
        total_difference = total_expected - totals["closing_net"]
        total_status, total_side = self._difference_direction(total_difference)
        return {
            "row_count": len(rows or []),
            "invalid_count": len(invalid_rows),
            "is_balanced": len(invalid_rows) == 0 and abs(total_difference) <= self.tolerance,
            "invalid_rows": invalid_rows,
            "totals": {
                "opening_net": totals["opening_net"],
                "period_net": totals["period_net"],
                "expected_closing_net": total_expected,
                "closing_net": totals["closing_net"],
                "difference_value": abs(total_difference),
                "difference": f"{abs(total_difference):g}",
                "direction": total_status,
                "direction_label": "لا يوجد فرق" if total_status == "balanced" else f"{total_side} بـ {abs(total_difference):g}",
                "larger_side_label": total_side,
            },
        }
