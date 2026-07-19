from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import json

import pandas as pd

from app.core.settings import settings
from app.core.storage_paths import build_upload_path, make_upload_relative, resolve_existing_upload_path
from .cache_io import TrialBalanceCacheIOMixin
from .preview_access import TrialBalancePreviewAccessMixin


class TrialBalanceStandardizedModelMixin(TrialBalanceCacheIOMixin, TrialBalancePreviewAccessMixin):
    def get_trial_balance_standardized_model(
        self,
        engagement_file,
        *,
        selected_sheet_name: str | None = None,
        header_row_number: int | None = None,
    ):
        if selected_sheet_name is None and header_row_number is None:
            cached_model = self._load_json_cache(self._standard_model_cache_path(engagement_file))
            if cached_model is not None:
                return cached_model
        preview = self.get_trial_balance_preview(
            engagement_file,
            selected_sheet_name=selected_sheet_name,
            header_row_number=header_row_number,
        )
        if preview is None:
            return None
        standard_model = preview["standardized_preview"].get("standard_model")
        if standard_model and selected_sheet_name is None and header_row_number is None:
            self._save_json_cache(self._standard_model_cache_path(engagement_file), standard_model)
        return standard_model

    def materialize_standardized_trial_balance(self, engagement_file):
        standard_model = self.get_trial_balance_standardized_model(engagement_file)
        if not standard_model or not standard_model.get("available"):
            return None

        output_dir = self._cache_dir_for_file(engagement_file)
        csv_path = output_dir / "trial_balance_standardized.csv"
        json_path = output_dir / "trial_balance_standardized_summary.json"

        rows = standard_model.get("rows", [])
        if rows:
            frame = pd.DataFrame(rows)
            frame.to_csv(csv_path, index=False, encoding="utf-8-sig")

        summary_payload = {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "row_count": standard_model.get("row_count", 0),
            "dropped_rows": standard_model.get("dropped_rows", 0),
            "account_columns_mode": standard_model.get("account_columns_mode"),
            "closing_mode": standard_model.get("closing_mode"),
            "totals": standard_model.get("totals", {}),
        }
        json_path.write_text(json.dumps(summary_payload, ensure_ascii=False, indent=2), encoding="utf-8")
        self._save_json_cache(self._standard_model_cache_path(engagement_file), standard_model)
        return {**standard_model, "csv_path": str(csv_path), "summary_path": str(json_path)}

    def save_standardized_model_excel_artifact(self, engagement_file):
        standard_model = self.get_trial_balance_standardized_model(engagement_file)
        if not standard_model or not standard_model.get("available"):
            return None
        export_dir = Path(settings.UPLOADS_DIR) / "tb_standardized" / f"file_{engagement_file.id}" / "exports"
        export_dir.mkdir(parents=True, exist_ok=True)
        output_path = export_dir / "standardized_trial_balance_saved.xlsx"
        standardized_excel_service = getattr(self, "standardized_excel_service", None)
        if standardized_excel_service is None:
            from app.services.excel import StandardizedMappingExcelService
            standardized_excel_service = StandardizedMappingExcelService(self)
        saved_path = standardized_excel_service.build_and_save_workbook(
            engagement_file=engagement_file,
            standard_model=standard_model,
            output_path=output_path,
        )
        engagement_file.trial_balance_standardized_excel_name = make_upload_relative(saved_path)
        engagement_file.trial_balance_standardized_generated_at = datetime.now(timezone.utc)
        if hasattr(self, "_update_current_version_from_file"):
            self._update_current_version_from_file(engagement_file)
        if hasattr(self, "repository") and hasattr(self.repository, "save"):
            self.repository.save(engagement_file)
        return saved_path

    def export_standardized_model_excel(self, engagement_file):
        existing_relative = str(getattr(engagement_file, "trial_balance_standardized_excel_name", "") or "").strip()
        if existing_relative:
            existing_path = resolve_existing_upload_path(existing_relative, search_roots=[Path(settings.UPLOADS_DIR) / "tb_standardized" / f"file_{engagement_file.id}" / "exports"])
            if existing_path.exists() and existing_path.suffix.lower() == ".xlsx":
                return existing_path
        raise ValueError("لا يوجد ملف Excel مبوب محفوظ لهذا الملف حتى الآن. احفظ التبويب أولاً ثم أعد المحاولة.")
