from __future__ import annotations

from typing import Any


def _find_active_difference_entry(self, payload: dict[str, Any], *, phase_key: str, difference_value: float, direction: str) -> dict[str, Any] | None:
    target = round(abs(float(difference_value or 0.0)), 6)
    for entry in payload.get("entries", []):
        if str(entry.get("entry_type")) != "difference_settlement":
            continue
        if str(entry.get("status")) in {"cancelled", "superseded"}:
            continue
        summary = entry.get("difference_summary") or {}
        if str(summary.get("phase_key")) != str(phase_key):
            continue
        if round(abs(float(summary.get("difference_value") or 0.0)), 6) == target and str(summary.get("direction")) == str(direction):
            return entry
    return None


def _suggest_account_adjustment_lines(
    self,
    *,
    standard_model: dict[str, Any],
    phase_key: str,
    direction: str,
    difference_value: float,
) -> list[dict[str, Any]]:
    validation = (standard_model or {}).get("balance_validation") or {}
    invalid_rows = list(validation.get("invalid_rows") or [])
    if not invalid_rows:
        return []

    phase_field = "opening_net" if phase_key == "opening" else "period_net"
    balance_layer = "opening" if phase_key == "opening" else "movement"
    preferred_sign = 1 if direction == "debit_larger" else -1
    candidates: list[dict[str, Any]] = []
    for row in invalid_rows:
        phase_amount = float(row.get(phase_field) or 0.0)
        if abs(phase_amount) <= 1e-9:
            continue
        row_difference_value = float(row.get("difference_value") or 0.0)
        if row_difference_value <= 1e-9:
            continue
        sign = 1 if phase_amount > 0 else -1
        score = 0 if sign == preferred_sign else 1
        candidates.append({
            "score": score,
            "phase_amount": phase_amount,
            "difference_value": row_difference_value,
            "account_code": str(row.get("account_code") or "").strip(),
            "account_name": str(row.get("account_name") or row.get("account_display") or "").strip(),
            "description": str(row.get("account_display") or row.get("account_name") or row.get("account_code") or "حساب").strip(),
            "balance_layer": balance_layer,
        })
    if not candidates:
        return []

    candidates.sort(
        key=lambda item: (
            item["score"],
            -abs(item["difference_value"]),
            -abs(item["phase_amount"]),
            item["account_code"],
            item["account_name"],
        )
    )
    remaining = round(abs(float(difference_value or 0.0)), 6)
    lines: list[dict[str, Any]] = []
    line_index = 1
    for candidate in candidates:
        if remaining <= 1e-6:
            break
        line_amount = min(remaining, abs(float(candidate["difference_value"] or 0.0)))
        if line_amount <= 1e-9:
            continue
        if direction == "debit_larger":
            debit = 0.0
            credit = line_amount
        else:
            debit = line_amount
            credit = 0.0
        lines.append({
            "line_id": str(line_index),
            "account_code": candidate["account_code"],
            "account_name": candidate["account_name"],
            "description": f"تسوية مقترحة على حساب {candidate['description']}",
            "debit": debit,
            "credit": credit,
            "line_role": "difference_account",
            "balance_layer": candidate["balance_layer"],
        })
        line_index += 1
        remaining = round(remaining - line_amount, 6)

    if remaining > 1e-6:
        if direction == "debit_larger":
            debit = 0.0
            credit = remaining
        else:
            debit = remaining
            credit = 0.0
        lines.append({
            "line_id": str(line_index),
            "account_code": "",
            "account_name": "",
            "description": "حدد الحساب المتسبب في الفرق",
            "debit": debit,
            "credit": credit,
            "line_role": "difference_account",
            "balance_layer": balance_layer,
        })
    return lines


def _build_difference_lines(self, *, standard_model: dict[str, Any], phase_key: str, diff_value: float, direction: str) -> list[dict[str, Any]]:
    lines = self._suggest_account_adjustment_lines(
        standard_model=standard_model,
        phase_key=phase_key,
        direction=direction,
        difference_value=diff_value,
    )
    total_debit = sum(float(line.get("debit") or 0.0) for line in lines)
    total_credit = sum(float(line.get("credit") or 0.0) for line in lines)
    if total_debit > total_credit:
        closing_debit, closing_credit = 0.0, total_debit - total_credit
    else:
        closing_debit, closing_credit = total_credit - total_debit, 0.0
    closing_line = {
        "line_id": str(len(lines) + 1),
        "account_code": "",
        "account_name": "",
        "description": "حساب إغلاق القيد",
        "debit": closing_debit,
        "credit": closing_credit,
        "line_role": "closing_account",
    }
    return [*lines, closing_line]
