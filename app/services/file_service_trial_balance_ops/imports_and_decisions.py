from __future__ import annotations

import json
from pathlib import Path

from app.core.settings import settings
from app.models.engagement_file import EngagementFile


class TrialBalanceImportsAndDecisionsMixin:
    def import_standardized_model_excel_update(self, *, engagement_file: EngagementFile, workbook_bytes: bytes) -> EngagementFile:
        if not workbook_bytes:
            raise ValueError("ملف Excel المرفوع فارغ.")
        temp_dir = Path(settings.UPLOADS_DIR) / "tb_standardized" / f"file_{engagement_file.id}" / "imports"
        temp_dir.mkdir(parents=True, exist_ok=True)
        temp_path = temp_dir / "import_standardized_roundtrip.xlsx"
        temp_path.write_bytes(workbook_bytes)
        standardized_excel_service = getattr(self, "standardized_excel_service", None)
        if standardized_excel_service is None:
            from app.services.excel import StandardizedMappingExcelService

            standardized_excel_service = StandardizedMappingExcelService(self)
        imported_rows = standardized_excel_service.import_roundtrip_tabs(temp_path)
        if not imported_rows:
            raise ValueError("لم يتم العثور على صفوف قابلة للتحديث داخل ملف Excel.")
        account_tabs = self._load_account_tabs_with_metadata(engagement_file.trial_balance_account_tabs_json)
        changed_row_uids: set[str] = set()
        for row in imported_rows:
            external_id = str(row.get("external_id") or "").strip()
            if not external_id:
                continue
            row_uid = external_id.split("-", 2)[-1] if external_id.startswith(f"TBMAP-{engagement_file.id}-") else ""
            if not row_uid:
                continue
            normalized_payload = self._normalize_account_tab_payload(
                {
                    "statement_tab": row.get("statement_tab"),
                    "main_tab": row.get("main_tab"),
                    "sub_tab": row.get("sub_tab"),
                    "detail_tab": row.get("detail_tab"),
                }
            )
            existed_before = self.classification_path_exists(
                normalized_payload["statement_tab"],
                normalized_payload["main_tab"],
                normalized_payload["sub_tab"],
                normalized_payload["detail_tab"],
            )
            path_id = self.resolve_or_create_classification_path(
                statement_name=normalized_payload["statement_tab"],
                main_tab=normalized_payload["main_tab"],
                sub_tab=normalized_payload["sub_tab"],
                detail_tab=normalized_payload["detail_tab"],
                allow_create_detail=True,
            )
            account_tabs[row_uid] = {
                **normalized_payload,
                "suggestion_source": "excel_roundtrip",
                "suggestion_source_label": "تحديث مستورد من Excel",
                "classification_origin": "system" if existed_before else "imported_new",
                "classification_origin_label": "من قاعدة النظام" if existed_before else "مستحدث من الملف",
                "classification_path_id": str(path_id or ""),
            }
            changed_row_uids.add(row_uid)
        engagement_file.trial_balance_account_tabs_json = json.dumps(account_tabs, ensure_ascii=False) if account_tabs else None
        self._update_current_version_from_file(engagement_file)
        self._invalidate_trial_balance_cache(engagement_file)
        saved = self.repository.save(engagement_file)
        self.materialize_standardized_trial_balance(saved)
        self.save_standardized_model_excel_artifact(saved)
        self._learn_from_tab_updates(saved, changed_row_uids, self._load_account_tabs_with_metadata(None))
        return saved

    def save_trial_balance_row_decision(
        self,
        *,
        engagement_file: EngagementFile,
        row_uid: str,
        decision: str,
    ) -> EngagementFile:
        clean_row_uid = (row_uid or "").strip()
        if not clean_row_uid:
            raise ValueError("معرّف الصف غير صالح.")
        clean_decision = (decision or "").strip().lower()
        if clean_decision not in {"include", "exclude", "clear"}:
            raise ValueError("قرار الصف غير صالح.")
        decisions = self._load_mapping(engagement_file.trial_balance_row_decisions_json)
        if clean_decision == "clear":
            decisions.pop(clean_row_uid, None)
        else:
            decisions[clean_row_uid] = clean_decision
        engagement_file.trial_balance_row_decisions_json = json.dumps(decisions, ensure_ascii=False) if decisions else None
        self._update_current_version_from_file(engagement_file)
        self._invalidate_trial_balance_cache(engagement_file)
        saved = self.repository.save(engagement_file)
        self.materialize_standardized_trial_balance(saved)
        return saved

    def save_trial_balance_row_decisions_bulk(
        self,
        *,
        engagement_file: EngagementFile,
        row_uids: list[str],
        decision: str,
    ) -> EngagementFile:
        clean_decision = (decision or "").strip().lower()
        if clean_decision not in {"include", "exclude", "clear"}:
            raise ValueError("قرار الصفوف المحدد غير صالح.")
        decisions = self._load_mapping(engagement_file.trial_balance_row_decisions_json)
        changed = False
        for row_uid in row_uids:
            clean_row_uid = str(row_uid or "").strip()
            if not clean_row_uid:
                continue
            changed = True
            if clean_decision == "clear":
                decisions.pop(clean_row_uid, None)
            else:
                decisions[clean_row_uid] = clean_decision
        if not changed:
            return engagement_file
        engagement_file.trial_balance_row_decisions_json = json.dumps(decisions, ensure_ascii=False) if decisions else None
        self._update_current_version_from_file(engagement_file)
        self._invalidate_trial_balance_cache(engagement_file)
        saved = self.repository.save(engagement_file)
        self.materialize_standardized_trial_balance(saved)
        return saved
