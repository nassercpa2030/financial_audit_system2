from __future__ import annotations

import re
from typing import Any


class StandardizedModelBuilderSupportMixin:
    def _build_standardized_model_unavailable_payload(self, *, mapping: dict[str, str], closing_pair_mode: bool) -> dict[str, Any]:
        return {
            "available": False,
            "reason": "يلزم اختيار أعمدة الحساب والرصيد الختامي حتى نبني النموذج الداخلي المعياري.",
            "rows": [],
            "preview_rows": [],
            "excluded_rows": [],
            "categorized_results": [],
            "row_count": 0,
            "dropped_rows": 0,
            "totals": {},
            "account_columns_mode": "compound" if mapping.get("account_display") else "split",
            "account_display_mapped": bool(mapping.get("account_display")),
            "account_split_available": bool(mapping.get("account_code") or mapping.get("account_name") or mapping.get("account_display")),
            "show_account_code_column": bool(mapping.get("account_code") or mapping.get("account_display")),
            "show_account_name_column": bool(mapping.get("account_name") or mapping.get("account_display")),
            "closing_mode": "pair" if closing_pair_mode else "balance",
            "balance_status": "unknown",
            "balance_label": "",
            "larger_side_label": "",
            "closing_difference": "",
            "account_statement_options": self.get_account_statement_options(),
            "account_main_tab_map": self.get_account_main_tab_map(),
            "account_sub_tab_map": self.get_account_sub_tab_map(),
            "account_detail_tab_map": self.get_account_detail_tab_map(),
        }

    @staticmethod
    def _standardized_numeric_fields() -> list[str]:
        return [
            "opening_debit", "opening_credit", "period_debit", "period_credit",
            "closing_debit", "closing_credit", "closing_balance",
        ]

    @staticmethod
    def _normalize_account_code_value(value: str) -> str:
        return re.sub(r"[^0-9]", "", str(value or "").strip())

    @staticmethod
    def _split_compound_account_value(value: str) -> tuple[str, str]:
        cleaned = " ".join(str(value or "").strip().split())
        if not cleaned:
            return "", ""
        parts = cleaned.split()
        if len(parts) >= 2:
            first_part = parts[0].strip()
            if re.sub(r"[^0-9]", "", first_part):
                return first_part, " ".join(parts[1:]).strip()
            last_part = parts[-1].strip()
            if re.sub(r"[^0-9]", "", last_part):
                return last_part, " ".join(parts[:-1]).strip()
        return "", cleaned

    def _build_phase_balance(self, debit_total: float, credit_total: float, phase_label: str) -> dict[str, str]:
        difference = debit_total - credit_total
        if abs(difference) < 0.000001:
            status = "balanced"
            label = f"{phase_label} متوازن"
            larger_side_label = "متعادل"
        elif difference > 0:
            status = "debit_larger"
            label = f"يوجد فرق في {phase_label}"
            larger_side_label = "المدين أكبر"
        else:
            status = "credit_larger"
            label = f"يوجد فرق في {phase_label}"
            larger_side_label = "الدائن أكبر"
        return {
            "status": status,
            "label": label,
            "larger_side_label": larger_side_label,
            "difference": self._format_numeric_value(abs(difference)),
            "debit_total": self._format_numeric_value(debit_total),
            "credit_total": self._format_numeric_value(credit_total),
        }
