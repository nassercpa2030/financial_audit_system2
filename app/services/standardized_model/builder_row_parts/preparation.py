from __future__ import annotations

from typing import Any

import pandas as pd

from app.models.engagement_file import EngagementFile


class StandardizedModelRowPreparationMixin:
    def _prepare_standardized_source_items(
        self,
        *,
        engagement_file: EngagementFile,
        data_frame: pd.DataFrame,
        mapping: dict[str, str],
        numeric_fields: list[str],
        row_decisions: dict[str, str],
        account_tabs: dict[str, dict[str, str]],
    ) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, float]]:
        totals = {key: 0.0 for key in numeric_fields}
        standardized_rows: list[dict[str, Any]] = []
        excluded_rows: list[dict[str, Any]] = []

        source_items = self._build_standardized_source_items(engagement_file=engagement_file, data_frame=data_frame, mapping=mapping)
        source_items = self.file_service.working_adjustment_service.apply_impacts_to_source_items(engagement_file, source_items)

        for item in source_items:
            self._normalize_standardized_source_item(item=item, mapping=mapping)
            exclusion_reasons, decision = self._resolve_standardized_row_exclusion(item=item, numeric_fields=numeric_fields, row_decisions=row_decisions)
            self._apply_standardized_tabs(item=item, engagement_file=engagement_file, account_tabs=account_tabs)

            if exclusion_reasons:
                excluded_rows.append({
                    "row_uid": item["row_uid"],
                    "source_row_number": item["source_row_number"],
                    "account_display": item["account_display"],
                    "account_code": item["account_code"],
                    "account_name": item["account_name"],
                    "opening_debit": self._format_numeric_value(item["opening_debit"]),
                    "opening_credit": self._format_numeric_value(item["opening_credit"]),
                    "period_debit": self._format_numeric_value(item["period_debit"]),
                    "period_credit": self._format_numeric_value(item["period_credit"]),
                    "closing_debit": self._format_numeric_value(item["closing_debit"]),
                    "closing_credit": self._format_numeric_value(item["closing_credit"]),
                    "reason": "، ".join(exclusion_reasons),
                    "decision": decision or "auto",
                    "is_manual": bool(item.get('is_manual')),
                })
                continue

            for field in numeric_fields:
                totals[field] += float(item[field])
            standardized_rows.append(item)

        return standardized_rows, excluded_rows, totals
