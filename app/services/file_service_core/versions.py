from __future__ import annotations

import gzip
from pathlib import Path
import shutil

from app.core.settings import settings
from app.core.storage_paths import make_upload_relative, resolve_existing_upload_path
from app.models.engagement_file import EngagementFile
from app.models.trial_balance_version import TrialBalanceVersion


class FileServiceCoreVersionsMixin:
    def list_trial_balance_versions(self, file_id: int) -> list[TrialBalanceVersion]:
        return list(self.version_repository.list_for_file(file_id))

    def get_current_trial_balance_version(self, file_id: int) -> TrialBalanceVersion | None:
        return self.version_repository.get_current_for_file(file_id)

    def set_current_trial_balance_version(self, engagement_file: EngagementFile, version_id: int) -> EngagementFile:
        version = self.version_repository.get_by_id(version_id)
        if version is None or version.file_id != engagement_file.id:
            raise ValueError("نسخة ميزان المراجعة المطلوبة غير موجودة.")
        self.version_repository.clear_current_for_file(engagement_file.id)
        version.is_current = True
        self.version_repository.save(version)
        self._sync_file_from_version(engagement_file, version)
        return self.repository.save(engagement_file)

    def _get_file_type_label(self, extension: str) -> str:
        if extension == ".csv":
            return "CSV"
        if extension == ".xlsx":
            return "Excel (.xlsx)"
        if extension == ".xls":
            return "Excel (.xls)"
        return extension

    def _get_trial_balance_absolute_path(self, engagement_file: EngagementFile) -> Path | None:
        if not engagement_file.trial_balance_stored_name:
            return None
        stored_path = resolve_existing_upload_path(
            engagement_file.trial_balance_stored_name,
            search_roots=[Path(settings.UPLOADS_DIR) / "trial_balances" / f"file_{engagement_file.id}"],
        )
        if stored_path is None or not stored_path.exists():
            return None
        normalized_relative = make_upload_relative(stored_path)
        if normalized_relative != engagement_file.trial_balance_stored_name:
            engagement_file.trial_balance_stored_name = normalized_relative
        if stored_path.suffix.lower() != ".gz":
            return stored_path
        if stored_path.suffix.lower() == ".gz":
            restore_dir = Path(settings.UPLOADS_DIR) / "restored" / f"file_{engagement_file.id}"
            restore_dir.mkdir(parents=True, exist_ok=True)
            restored_name = Path(stored_path.stem).name
            restored_path = restore_dir / restored_name
            source_mtime = stored_path.stat().st_mtime
            target_mtime = restored_path.stat().st_mtime if restored_path.exists() else 0
            if (not restored_path.exists()) or source_mtime > target_mtime:
                with gzip.open(stored_path, "rb") as source_handle, open(restored_path, "wb") as target_handle:
                    shutil.copyfileobj(source_handle, target_handle)
            return restored_path
        return stored_path

    def _get_current_version(self, engagement_file: EngagementFile) -> TrialBalanceVersion | None:
        return self.version_repository.get_current_for_file(engagement_file.id)

    def _sync_file_from_version(self, engagement_file: EngagementFile, version: TrialBalanceVersion) -> None:
        engagement_file.trial_balance_original_name = version.original_name
        engagement_file.trial_balance_stored_name = version.stored_filename
        engagement_file.trial_balance_uploaded_at = version.uploaded_at
        engagement_file.trial_balance_note = version.note
        engagement_file.trial_balance_selected_sheet = version.selected_sheet
        engagement_file.trial_balance_header_row_index = version.header_row_index
        engagement_file.trial_balance_mapping_json = version.mapping_json
        engagement_file.trial_balance_row_decisions_json = version.row_decisions_json
        engagement_file.trial_balance_account_tabs_json = version.account_tabs_json
        engagement_file.trial_balance_manual_rows_json = version.manual_rows_json

    def _update_current_version_from_file(self, engagement_file: EngagementFile) -> None:
        current_version = self._get_current_version(engagement_file)
        if current_version is None:
            return
        current_version.original_name = engagement_file.trial_balance_original_name
        current_version.stored_filename = engagement_file.trial_balance_stored_name
        current_version.uploaded_at = engagement_file.trial_balance_uploaded_at
        current_version.note = engagement_file.trial_balance_note
        current_version.selected_sheet = engagement_file.trial_balance_selected_sheet
        current_version.header_row_index = engagement_file.trial_balance_header_row_index
        current_version.mapping_json = engagement_file.trial_balance_mapping_json
        current_version.row_decisions_json = engagement_file.trial_balance_row_decisions_json
        current_version.account_tabs_json = engagement_file.trial_balance_account_tabs_json
        current_version.manual_rows_json = engagement_file.trial_balance_manual_rows_json
        self.version_repository.save(current_version)
