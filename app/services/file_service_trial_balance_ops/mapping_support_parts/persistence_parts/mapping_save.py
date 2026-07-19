from __future__ import annotations

import json

from app.models.engagement_file import EngagementFile


def save_trial_balance_mapping(
    self,
    *,
    engagement_file: EngagementFile,
    selected_sheet_name: str | None,
    header_row_number: int | None,
    mapping: dict[str, str],
) -> EngagementFile:
    preview = self.get_trial_balance_preview(
        engagement_file,
        selected_sheet_name=selected_sheet_name,
        header_row_number=header_row_number,
    )
    if preview is None:
        raise ValueError("لا يوجد ملف ميزان مراجعة محفوظ لهذا الملف.")

    standardized_preview = preview["standardized_preview"]
    if not standardized_preview["available"]:
        raise ValueError("لا يمكن حفظ الربط قبل اعتماد صف عناوين صالح.")

    valid_indices = {str(option["index"]) for option in standardized_preview["column_options"]}
    clean_mapping: dict[str, str] = {}
    usage_map: dict[str, list[str]] = {}
    account_fields = {"account_display", "account_code", "account_name"}

    for field_key, _ in self.COLUMN_MAPPING_FIELDS:
        raw_value = (mapping.get(field_key) or "").strip()
        if not raw_value:
            continue
        if raw_value not in valid_indices:
            raise ValueError(f"الاختيار المحفوظ للحقل {field_key} غير صالح.")

        previous_fields = usage_map.setdefault(raw_value, [])
        if previous_fields:
            repeated_with_account_fields_only = all(item in account_fields for item in previous_fields + [field_key])
            if not repeated_with_account_fields_only:
                repeated_labels = "، ".join(previous_fields + [field_key])
                raise ValueError(
                    f"لا يمكن استخدام العمود نفسه لأكثر من حقل في هذه المجموعة. التكرار الحالي بين: {repeated_labels}."
                )
        previous_fields.append(field_key)
        clean_mapping[field_key] = raw_value

    if not any(clean_mapping.get(key) for key in ["account_display", "account_code", "account_name"]):
        raise ValueError("اختر عمود الحساب كما يظهر، أو اختر عمود رقم الحساب، أو اختر عمود اسم الحساب على الأقل.")

    has_closing_pair = bool(clean_mapping.get("closing_debit") or clean_mapping.get("closing_credit"))
    has_closing_balance = bool(clean_mapping.get("closing_balance"))
    if has_closing_pair and has_closing_balance:
        raise ValueError("اختر أحد أسلوبي الرصيد الختامي فقط: إما مدين/دائن، أو الرصيد النهائي الصافي.")
    if not has_closing_pair and not has_closing_balance:
        raise ValueError("حدّد الرصيد الختامي إما بعمود صافي واحد أو بعمودي مدين ودائن.")

    engagement_file.trial_balance_selected_sheet = preview["selected_sheet_name"]
    engagement_file.trial_balance_header_row_index = preview["header_detection"]["header_row_index"]
    engagement_file.trial_balance_mapping_json = json.dumps(clean_mapping, ensure_ascii=False)
    engagement_file.trial_balance_row_decisions_json = None
    engagement_file.trial_balance_account_tabs_json = None
    engagement_file.trial_balance_manual_rows_json = None
    engagement_file.trial_balance_standardized_excel_name = None
    engagement_file.trial_balance_standardized_generated_at = None
    self._update_current_version_from_file(engagement_file)
    self._invalidate_trial_balance_cache(engagement_file)
    saved_file = self.repository.save(engagement_file)
    self._apply_uploaded_tab_columns(saved_file)
    self.materialize_standardized_trial_balance(saved_file)
    self.save_standardized_model_excel_artifact(saved_file)
    try:
        standard_model = self.get_trial_balance_standardized_model(saved_file)
        self.working_adjustment_service.ensure_difference_entry(saved_file, standard_model)
    except Exception:
        pass
    return saved_file
