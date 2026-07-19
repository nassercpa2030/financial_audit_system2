from __future__ import annotations

from typing import Any

import pandas as pd

from app.models.engagement_file import EngagementFile

from .builder_outputs import StandardizedModelBuilderOutputsMixin
from .builder_rows import StandardizedModelBuilderRowsMixin
from .builder_support import StandardizedModelBuilderSupportMixin


class StandardizedModelBuilderMixin(
    StandardizedModelBuilderOutputsMixin,
    StandardizedModelBuilderRowsMixin,
    StandardizedModelBuilderSupportMixin,
):
    def _build_standardized_model(
        self,
        *,
        engagement_file: EngagementFile,
        data_frame: pd.DataFrame,
        mapping: dict[str, str],
        headers: list[str],
        row_decisions: dict[str, str],
        account_tabs: dict[str, dict[str, str]],
    ) -> dict[str, Any]:
        account_ready = bool(mapping.get("account_display") or mapping.get("account_code") or mapping.get("account_name"))
        closing_pair_mode = bool(mapping.get("closing_debit") or mapping.get("closing_credit"))
        closing_balance_mode = bool(mapping.get("closing_balance"))
        if not account_ready or not (closing_pair_mode or closing_balance_mode):
            return self._build_standardized_model_unavailable_payload(mapping=mapping, closing_pair_mode=closing_pair_mode)

        numeric_fields = self._standardized_numeric_fields()
        standardized_rows, excluded_rows, totals = self._prepare_standardized_source_items(
            engagement_file=engagement_file,
            data_frame=data_frame,
            mapping=mapping,
            numeric_fields=numeric_fields,
            row_decisions=row_decisions,
            account_tabs=account_tabs,
        )
        outputs = self._build_standardized_model_outputs(standardized_rows=standardized_rows, totals=totals)

        return {
            "available": True,
            "reason": "تم بناء نموذج داخلي موحد لميزان المراجعة من الأعمدة المعتمدة، مع استبعاد الصفوف الفارغة وصفوف الإجماليات وصفوف الصافي، وإتاحة مراجعة الصفوف المستبعدة يدويًا.",
            "rows": outputs["export_rows"],
            "preview_rows": outputs["preview_rows"],
            "excluded_rows": excluded_rows,
            "categorized_results": outputs["categorized_results"],
            "pivot_rows": outputs["pivot_rows"],
            "pivot_summary": outputs["pivot_summary"],
            "preliminary_statements": outputs["preliminary_statements"],
            "unclassified_rows": outputs["unclassified_rows"],
            "classified_rows_count": len(outputs["export_rows"]) - len(outputs["unclassified_rows"]),
            "unclassified_rows_count": len(outputs["unclassified_rows"]),
            "suggested_rows_count": len([row for row in standardized_rows if row.get("suggestion_source")]),
            "row_count": len(outputs["export_rows"]),
            "dropped_rows": len(excluded_rows),
            "totals": outputs["totals_payload"],
            "account_columns_mode": "compound" if mapping.get("account_display") else "split",
            "account_display_mapped": bool(mapping.get("account_display")),
            "account_split_available": bool(mapping.get("account_code") or mapping.get("account_name") or mapping.get("account_display")),
            "show_account_code_column": bool(mapping.get("account_code") or mapping.get("account_display")),
            "show_account_name_column": bool(mapping.get("account_name") or mapping.get("account_display")),
            "closing_mode": "pair" if closing_pair_mode and not closing_balance_mode else "balance",
            "balance_status": outputs["closing_balance_info"]["status"],
            "balance_label": outputs["closing_balance_info"]["label"],
            "larger_side_label": outputs["closing_balance_info"]["larger_side_label"],
            "closing_difference": outputs["closing_balance_info"]["difference"],
            "phase_balances": outputs["phase_balances"],
            "account_statement_options": self.get_account_statement_options(),
            "account_main_tab_map": self.get_account_main_tab_map(),
            "account_sub_tab_map": self.get_account_sub_tab_map(),
            "account_detail_tab_map": self.get_account_detail_tab_map(),
            "readiness": outputs["readiness"],
            "balance_validation": outputs["balance_validation"],
        }
