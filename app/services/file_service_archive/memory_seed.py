from __future__ import annotations

import json
from typing import Any

from app.models.engagement_file import EngagementFile
from app.models.standardized_account_memory import StandardizedAccountMemory
from app.models.trial_balance_version import TrialBalanceVersion
from app.core.public_codes import build_public_code


class FileServiceArchiveMemorySeedMixin:
    def _seed_standardized_account_memory(self, *, engagement_file: EngagementFile, current_version: TrialBalanceVersion, standard_model: dict[str, Any], source_json_name: str) -> None:
        rows = list(standard_model.get("rows") or [])
        if not rows:
            return
        for row in rows:
            normalized_name = self.classification_service.normalize_account_lookup_name(str(row.get("account_name") or row.get("account_display") or ""))
            if not normalized_name:
                continue
            statement_tab = str(row.get("statement_tab") or self.classification_service.infer_statement_from_main_tab(str(row.get("main_tab") or "")) or "غير مبوب").strip() or "غير مبوب"
            main_tab = str(row.get("main_tab") or "غير مبوب").strip() or "غير مبوب"
            sub_tab = str(row.get("sub_tab") or "غير محدد").strip() or "غير محدد"
            detail_tab = str(row.get("detail_tab") or "غير محدد").strip() or "غير محدد"
            classification_path_id = row.get("classification_path_id") or self.classification_memory_repository.resolve_classification_path_id(
                statement_name=statement_tab, main_tab=main_tab, sub_tab=sub_tab, detail_tab=detail_tab
            )
            existing = self.repository.session.query(StandardizedAccountMemory).filter(
                StandardizedAccountMemory.client_id == engagement_file.client_id,
                StandardizedAccountMemory.normalized_account_name == normalized_name,
                StandardizedAccountMemory.classification_path_id == classification_path_id,
            ).first()
            snapshot_payload = {
                "account_display": row.get("account_display"),
                "account_code": row.get("account_code"),
                "account_name": row.get("account_name"),
                "statement_tab": statement_tab,
                "main_tab": main_tab,
                "sub_tab": sub_tab,
                "detail_tab": detail_tab,
            }
            if existing is None:
                existing = StandardizedAccountMemory(
                    client_id=engagement_file.client_id,
                    file_id=engagement_file.id,
                    trial_balance_version_id=current_version.id,
                    source_json_name=source_json_name,
                    account_name_sample=str(row.get("account_name") or row.get("account_display") or "").strip() or None,
                    account_code_sample=str(row.get("account_code") or "").strip() or None,
                    normalized_account_name=normalized_name,
                    statement_tab=statement_tab,
                    main_tab=main_tab,
                    sub_tab=sub_tab,
                    detail_tab=detail_tab,
                    classification_path_id=classification_path_id,
                    is_confirmed=True,
                    usage_count=1,
                    accepted_count=1,
                    row_snapshot_json=json.dumps(snapshot_payload, ensure_ascii=False),
                )
                self.repository.session.add(existing)
                self.repository.session.flush()
                existing.public_code = build_public_code("SAM", existing.id)
            else:
                existing.file_id = engagement_file.id
                existing.trial_balance_version_id = current_version.id
                existing.source_json_name = source_json_name
                existing.account_name_sample = existing.account_name_sample or (str(row.get("account_name") or row.get("account_display") or "").strip() or None)
                existing.account_code_sample = existing.account_code_sample or (str(row.get("account_code") or "").strip() or None)
                existing.statement_tab = statement_tab
                existing.main_tab = main_tab
                existing.sub_tab = sub_tab
                existing.detail_tab = detail_tab
                existing.classification_path_id = classification_path_id
                existing.is_confirmed = True
                existing.usage_count = int(existing.usage_count or 0) + 1
                existing.accepted_count = int(existing.accepted_count or 0) + 1
                existing.row_snapshot_json = json.dumps(snapshot_payload, ensure_ascii=False)
