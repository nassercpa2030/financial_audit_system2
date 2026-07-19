from __future__ import annotations


class TrialBalancePreviewAccessMixin:
    def get_trial_balance_preview(
        self,
        engagement_file,
        *,
        selected_sheet_name: str | None = None,
        header_row_number: int | None = None,
        preview_rows: int = 12,
    ):
        return self.tb_parser.build_preview(
            engagement_file=engagement_file,
            file_path=self._get_trial_balance_absolute_path(engagement_file),
            selected_sheet_name=selected_sheet_name,
            header_row_number=header_row_number,
            preview_rows=preview_rows,
        )
