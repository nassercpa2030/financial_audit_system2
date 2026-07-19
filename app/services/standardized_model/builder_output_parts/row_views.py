from __future__ import annotations

from typing import Any


class StandardizedModelOutputRowsMixin:
    def _build_standardized_unclassified_rows(self, standardized_rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        rows = []
        for row in standardized_rows:
            if row["statement_tab"] == "غير مبوب" or row["main_tab"] == "غير مبوب" or row["sub_tab"] == "غير محدد" or row["detail_tab"] == "غير محدد":
                rows.append({
                    "row_uid": row["row_uid"],
                    "source_row_number": row["source_row_number"],
                    "account_display": row["account_display"],
                    "account_code": row["account_code"],
                    "account_name": row["account_name"],
                    "statement_tab": row["statement_tab"],
                    "main_tab": row["main_tab"],
                    "sub_tab": row["sub_tab"],
                    "detail_tab": row["detail_tab"],
                    "suggestion_source_label": row.get("suggestion_source_label") or '',
                    "suggestion_confidence": row.get("suggestion_confidence") or '',
                    "closing_debit": self._format_numeric_value(row["closing_debit"]),
                    "closing_credit": self._format_numeric_value(row["closing_credit"]),
                    "is_manual": bool(row.get('is_manual')),
                    "opening_debit": self._format_numeric_value(row["opening_debit"]),
                    "opening_credit": self._format_numeric_value(row["opening_credit"]),
                    "period_debit": self._format_numeric_value(row["period_debit"]),
                    "period_credit": self._format_numeric_value(row["period_credit"]),
                    "closing_balance": self._format_numeric_value(row["closing_balance_abs"]),
                })
        return rows

    def _build_standardized_preview_rows(self, standardized_rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        rows = []
        for row in standardized_rows[:12]:
            rows.append({
                "row_uid": row["row_uid"],
                "account_display": row["account_display"],
                "account_code": row["account_code"],
                "account_name": row["account_name"],
                "statement_tab": row["statement_tab"],
                "main_tab": row["main_tab"],
                "sub_tab": row["sub_tab"],
                "detail_tab": row["detail_tab"],
                "account_tab": row["account_tab"],
                "opening_debit": self._format_numeric_value(row["opening_debit"]),
                "opening_credit": self._format_numeric_value(row["opening_credit"]),
                "period_debit": self._format_numeric_value(row["period_debit"]),
                "period_credit": self._format_numeric_value(row["period_credit"]),
                "closing_debit": self._format_numeric_value(row["closing_debit"]),
                "closing_credit": self._format_numeric_value(row["closing_credit"]),
                "closing_balance": self._format_numeric_value(row["closing_balance_abs"]),
                "closing_side": row["closing_side"],
                "is_manual": bool(row.get('is_manual')),
                "classification_status": row.get('classification_status'),
                "classification_status_label": row.get('classification_status_label'),
                "classification_origin": row.get('classification_origin') or '',
                "tab_source_display": row.get('tab_source_display') or '',
                "classification_origin_label": row.get('classification_origin_label') or '',
                "external_id": row.get('external_id') or '',
            })
        return rows

    def _build_standardized_export_rows(self, standardized_rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        rows = []
        for row in standardized_rows:
            rows.append({
                "row_uid": row["row_uid"],
                "source_row_number": row["source_row_number"],
                "account_display": row["account_display"],
                "account_code": row["account_code"],
                "account_name": row["account_name"],
                "statement_tab": row["statement_tab"],
                "main_tab": row["main_tab"],
                "sub_tab": row["sub_tab"],
                "detail_tab": row["detail_tab"],
                "account_tab": row["account_tab"],
                "opening_debit": row["opening_debit"],
                "opening_credit": row["opening_credit"],
                "period_debit": row["period_debit"],
                "period_credit": row["period_credit"],
                "closing_debit": row["closing_debit"],
                "closing_credit": row["closing_credit"],
                "closing_balance": row["closing_balance_abs"],
                "closing_side": row["closing_side"],
                "classification_status": row.get('classification_status'),
                "classification_status_label": row.get('classification_status_label'),
                "classification_origin": row.get('classification_origin') or '',
                "tab_source_display": row.get('tab_source_display') or '',
                "classification_origin_label": row.get('classification_origin_label') or '',
                "external_id": row.get('external_id') or '',
            })
        return rows
