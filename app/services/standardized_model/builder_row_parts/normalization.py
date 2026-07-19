from __future__ import annotations

from typing import Any


class StandardizedModelRowNormalizationMixin:
    def _normalize_standardized_source_item(self, *, item: dict[str, Any], mapping: dict[str, str]) -> None:
        closing_pair_mode = bool(mapping.get("closing_debit") or mapping.get("closing_credit"))
        closing_balance_mode = bool(mapping.get("closing_balance"))

        if item["account_display"] and not item["account_code"] and not item["account_name"]:
            parsed_code, parsed_name = self._split_compound_account_value(item["account_display"])
            item["account_code"] = parsed_code
            item["account_name"] = parsed_name
        elif item["account_display"]:
            display_normalized = self._normalize_account_code_value(item["account_display"])
            name_normalized = self._normalize_account_code_value(item["account_name"])
            if not item["account_code"] and display_normalized and display_normalized != name_normalized:
                item["account_code"] = item["account_display"]
                if item["account_name"] == item["account_display"]:
                    item["account_name"] = ""
            if item["account_code"] == item["account_display"] and item["account_name"]:
                item["account_display"] = " - ".join(part for part in [item["account_code"], item["account_name"]] if part)
            elif item["account_code"] == item["account_display"]:
                item["account_code"] = ""
            if item["account_name"] == item["account_display"]:
                item["account_name"] = ""

        if not item["account_display"]:
            item["account_display"] = " - ".join(part for part in [item["account_code"], item["account_name"]] if part)

        if closing_pair_mode and not closing_balance_mode:
            item["closing_balance"] = item["closing_debit"] - item["closing_credit"]
        elif closing_balance_mode:
            balance_value = float(item["closing_balance"])
            item["closing_debit"] = balance_value if balance_value > 0 else 0.0
            item["closing_credit"] = abs(balance_value) if balance_value < 0 else 0.0

    def _resolve_standardized_row_exclusion(self, *, item: dict[str, Any], numeric_fields: list[str], row_decisions: dict[str, str]) -> tuple[list[str], str]:
        aggregate_keywords = ["اجمالي", "الإجمالي", "المجموع", "مجموع", "subtotal", "total"]
        derived_keywords = ["صافي", "net"]
        non_zero_numeric = any(abs(float(item[field])) > 0 for field in numeric_fields)
        has_account = any(str(item[field]).strip() for field in ["account_display", "account_code", "account_name"])
        account_text = " ".join(str(item[field]).strip().lower() for field in ["account_display", "account_code", "account_name"] if str(item[field]).strip())
        auto_reasons: list[str] = []
        if not item.get('is_manual') and any(keyword in account_text for keyword in aggregate_keywords):
            auto_reasons.append("صف إجمالي/مجموع")
        if not item.get('is_manual') and any(keyword in account_text for keyword in derived_keywords):
            auto_reasons.append("صف صافي/اشتقاقي")
        if not item.get('is_manual') and not has_account and not non_zero_numeric:
            auto_reasons.append("صف فارغ")

        decision = (row_decisions.get(item["row_uid"]) or "").strip().lower()
        if decision == "exclude":
            exclusion_reasons = ["استبعاد يدوي بواسطة المراجع"]
        elif decision == "include":
            exclusion_reasons = []
        else:
            exclusion_reasons = auto_reasons
        item["account_text"] = account_text
        return exclusion_reasons, decision
