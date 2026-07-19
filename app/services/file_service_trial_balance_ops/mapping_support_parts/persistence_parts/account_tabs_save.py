from __future__ import annotations

import json

from app.models.engagement_file import EngagementFile


def save_trial_balance_account_tabs(
    self,
    *,
    engagement_file: EngagementFile,
    account_tabs: dict[str, dict[str, str]],
    merge_existing: bool = True,
) -> EngagementFile:
    previous_tabs_with_meta = self._load_account_tabs_with_metadata(engagement_file.trial_balance_account_tabs_json)
    clean_tabs: dict[str, dict[str, str]] = previous_tabs_with_meta.copy() if merge_existing else {}
    changed_row_uids: set[str] = set()
    for row_uid, tab_payload in account_tabs.items():
        clean_row_uid = str(row_uid or "").strip()
        if not clean_row_uid:
            continue
        normalized_payload = self._normalize_account_tab_payload(tab_payload)
        existing_meta = clean_tabs.get(clean_row_uid, {})
        path_id = self.resolve_or_create_classification_path(
            statement_name=normalized_payload["statement_tab"],
            main_tab=normalized_payload["main_tab"],
            sub_tab=normalized_payload["sub_tab"],
            detail_tab=normalized_payload["detail_tab"],
            allow_create_detail=True,
        )
        clean_tabs[clean_row_uid] = {
            "statement_tab": normalized_payload["statement_tab"],
            "main_tab": normalized_payload["main_tab"],
            "sub_tab": normalized_payload["sub_tab"],
            "detail_tab": normalized_payload["detail_tab"],
            "suggestion_source": existing_meta.get("suggestion_source", "manual"),
            "suggestion_source_label": existing_meta.get("suggestion_source_label", "تعديل يدوي"),
            "suggestion_confidence": existing_meta.get("suggestion_confidence", ""),
            "classification_origin": "manual",
            "classification_origin_label": "تعديل يدوي",
            "classification_path_id": str(path_id or existing_meta.get("classification_path_id", "")),
        }
        changed_row_uids.add(clean_row_uid)
    engagement_file.trial_balance_account_tabs_json = json.dumps(clean_tabs, ensure_ascii=False) if clean_tabs else None
    self._update_current_version_from_file(engagement_file)
    self._invalidate_trial_balance_cache(engagement_file)
    saved = self.repository.save(engagement_file)
    self.materialize_standardized_trial_balance(saved)
    self.save_standardized_model_excel_artifact(saved)
    self._learn_from_tab_updates(saved, changed_row_uids, previous_tabs_with_meta)
    return saved
