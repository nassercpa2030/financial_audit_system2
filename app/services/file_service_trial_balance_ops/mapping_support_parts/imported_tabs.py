from __future__ import annotations

import json

from app.models.engagement_file import EngagementFile


def _apply_uploaded_tab_columns(self, engagement_file: EngagementFile) -> None:
    imported_rows = self.tb_parser.extract_uploaded_account_tabs(
        engagement_file=engagement_file,
        file_path=self._get_trial_balance_absolute_path(engagement_file),
    )
    if not imported_rows:
        return
    existing_tabs = self._load_account_tabs_with_metadata(engagement_file.trial_balance_account_tabs_json)
    changed = False
    for item in imported_rows:
        row_uid = str(item.get("row_uid") or "").strip()
        if not row_uid:
            continue
        cleaned_payload = self.canonicalize_imported_classification_payload(
            statement_tab=self._normalize_imported_tab_label(item.get("statement_tab")),
            main_tab=self._normalize_imported_tab_label(item.get("main_tab")),
            sub_tab=self._normalize_imported_tab_label(item.get("sub_tab")),
            detail_tab=self._normalize_imported_tab_label(item.get("detail_tab")),
        )
        statement_tab = cleaned_payload["statement_tab"]
        main_tab = cleaned_payload["main_tab"]
        sub_tab = cleaned_payload["sub_tab"]
        detail_tab = cleaned_payload["detail_tab"]
        if not any([statement_tab, main_tab, sub_tab, detail_tab]):
            continue
        normalized_payload = self._normalize_account_tab_payload(cleaned_payload)
        existed_before = self.classification_path_exists(
            normalized_payload["statement_tab"],
            normalized_payload["main_tab"],
            normalized_payload["sub_tab"],
            normalized_payload["detail_tab"],
        )
        origin_source = "system"
        origin_label = "من قاعدة النظام"
        path_id = self.resolve_or_create_classification_path(
            statement_name=normalized_payload["statement_tab"],
            main_tab=normalized_payload["main_tab"],
            sub_tab=normalized_payload["sub_tab"],
            detail_tab=normalized_payload["detail_tab"],
            allow_create_detail=True,
        )
        if path_id and not existed_before:
            origin_source = "imported_new"
            origin_label = "مستحدث من الملف"
        elif path_id:
            origin_source = "system"
            origin_label = "من قاعدة النظام"
        existing_tabs[row_uid] = {
            **normalized_payload,
            "suggestion_source": "imported_excel",
            "suggestion_source_label": "مستورد من الميزان المرفوع",
            "classification_origin": origin_source,
            "classification_origin_label": origin_label,
            "classification_path_id": str(path_id or normalized_payload.get("classification_path_id") or ""),
        }
        changed = True
    if changed:
        engagement_file.trial_balance_account_tabs_json = json.dumps(existing_tabs, ensure_ascii=False)
        self._update_current_version_from_file(engagement_file)
        self.repository.save(engagement_file)
