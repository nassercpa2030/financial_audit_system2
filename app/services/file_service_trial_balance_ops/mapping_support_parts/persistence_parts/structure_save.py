from __future__ import annotations

from app.models.engagement_file import EngagementFile


def save_trial_balance_structure(
    self,
    *,
    engagement_file: EngagementFile,
    selected_sheet_name: str | None,
    header_row_number: int | None,
) -> EngagementFile:
    preview = self.get_trial_balance_preview(
        engagement_file,
        selected_sheet_name=selected_sheet_name,
        header_row_number=header_row_number,
    )
    if preview is None:
        raise ValueError("لا يوجد ملف ميزان مراجعة محفوظ لهذا الملف.")

    if header_row_number is not None:
        if header_row_number < 1:
            raise ValueError("رقم صف العناوين يجب أن يبدأ من 1 على الأقل.")
        if header_row_number > preview["total_rows"]:
            raise ValueError("رقم صف العناوين أكبر من عدد صفوف الملف.")
        engagement_file.trial_balance_header_row_index = header_row_number - 1
    else:
        engagement_file.trial_balance_header_row_index = None

    engagement_file.trial_balance_selected_sheet = preview["selected_sheet_name"]
    engagement_file.trial_balance_mapping_json = None
    engagement_file.trial_balance_row_decisions_json = None
    engagement_file.trial_balance_account_tabs_json = None
    engagement_file.trial_balance_manual_rows_json = None
    engagement_file.trial_balance_standardized_excel_name = None
    engagement_file.trial_balance_standardized_generated_at = None
    self._update_current_version_from_file(engagement_file)
    self._invalidate_trial_balance_cache(engagement_file)
    saved_file = self.repository.save(engagement_file)
    try:
        standard_model = self.get_trial_balance_standardized_model(saved_file)
        self.working_adjustment_service.ensure_difference_entry(saved_file, standard_model)
    except Exception:
        pass
    return saved_file
