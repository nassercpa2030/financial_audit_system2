from __future__ import annotations

from datetime import date, datetime
from pathlib import Path
import re

from fastapi import UploadFile

from app.core.settings import settings
from app.core.storage_paths import make_upload_relative
from app.models.access_control import User
from app.models.engagement_file import EngagementFile
from app.models.trial_balance_version import TrialBalanceVersion


class FileServiceCoreLifecycleMixin:
    def transition_to_review(self, engagement_file: EngagementFile, *, current_user: User | None = None) -> EngagementFile:
        standard_model = self.get_trial_balance_standardized_model(engagement_file)
        if not standard_model or not standard_model.get("available"):
            raise ValueError("لا يمكن الانتقال إلى المراجعة قبل تجهيز النموذج المعياري.")
        readiness = (standard_model.get("readiness") or {})
        blockers = list(readiness.get("blockers") or [])
        if blockers:
            raise ValueError("لا يمكن الانتقال إلى المراجعة قبل معالجة موانع الجاهزية الحالية.")
        engagement_file.file_status = "under_review"
        engagement_file.review_transitioned_at = datetime.utcnow()
        engagement_file.review_transitioned_by_user_id = getattr(current_user, "id", None)
        return self.repository.save(engagement_file)

    def reopen_for_preparation(self, engagement_file: EngagementFile) -> EngagementFile:
        engagement_file.file_status = "in_progress"
        return self.repository.save(engagement_file)

    def create_file(
        self,
        *,
        client_id: int,
        period_end: date,
        fiscal_year_label: str,
        file_status: str,
        report_language: str,
        system_language: str,
        external_reference: str | None,
        reviewer_name: str | None,
        audit_manager_name: str | None,
        notes_summary: str | None,
        current_user: User | None = None,
    ) -> EngagementFile:
        organization_id = getattr(current_user, 'organization_id', None)
        client = self.repository.get_client_by_id(client_id, organization_id=organization_id)
        if client is None:
            raise ValueError("العميل المختار غير موجود أو خارج نطاق المنشأة الحالية.")

        normalized_client_name = client.name_ar.strip()
        normalized_fiscal_year_label = fiscal_year_label.strip()
        if not normalized_fiscal_year_label:
            raise ValueError("تعريف السنة المالية مطلوب.")

        effective_organization = client.organization or getattr(current_user, 'organization', None)
        if effective_organization is None:
            raise ValueError("تعذر تحديد المنشأة المالكة للملف الجديد.")

        owner_team_id = client.audit_team_id or getattr(current_user, 'team_id', None)
        created_by_user_id = getattr(current_user, 'id', None)

        engagement_file = EngagementFile(
            organization_id=effective_organization.id,
            client_id=client.id,
            client_name=normalized_client_name,
            period_end=period_end,
            fiscal_year_label=normalized_fiscal_year_label,
            report_language=report_language,
            system_language=system_language,
            external_reference=(external_reference or "").strip() or None,
            reviewer_name=(reviewer_name or "").strip() or None,
            audit_manager_name=(audit_manager_name or "").strip() or None,
            notes_summary=(notes_summary or "").strip() or None,
            owner_team_id=owner_team_id,
            created_by_user_id=created_by_user_id,
        )
        return self.repository.create(engagement_file)

    def upload_trial_balance(
        self,
        *,
        engagement_file: EngagementFile,
        trial_balance_file: UploadFile,
        note: str | None,
    ) -> EngagementFile:
        if not trial_balance_file.filename:
            raise ValueError("اختر ملف ميزان المراجعة أولًا.")

        extension = Path(trial_balance_file.filename).suffix.lower()
        if extension not in {".xlsx", ".xls", ".csv"}:
            raise ValueError("صيغة الملف غير مدعومة حاليًا. استخدم Excel أو CSV.")

        safe_name = re.sub(r"[^A-Za-z0-9._-]+", "_", Path(trial_balance_file.filename).name)
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        stored_name = f"tb_{engagement_file.id}_{timestamp}_{safe_name}"

        destination_dir = Path(settings.UPLOADS_DIR) / "trial_balances" / f"file_{engagement_file.id}"
        destination_dir.mkdir(parents=True, exist_ok=True)
        destination_path = destination_dir / stored_name

        content = trial_balance_file.file.read()
        if not content:
            raise ValueError("الملف المرفوع فارغ.")

        destination_path.write_bytes(content)

        previous_same_file_version = self.version_repository.get_latest_for_file(engagement_file.id)
        next_version_number = self.version_repository.get_next_version_number(engagement_file.id)

        new_version = TrialBalanceVersion(
            file_id=engagement_file.id,
            organization_id=engagement_file.organization_id,
            version_number=next_version_number,
            is_current=True,
            original_name=trial_balance_file.filename,
            stored_filename=make_upload_relative(destination_path),
            uploaded_at=datetime.utcnow(),
            note=(note or "").strip() or None,
            selected_sheet=None,
            header_row_index=None,
            mapping_json=None,
            row_decisions_json=None,
            account_tabs_json=None,
            manual_rows_json=None,
            auto_tab_matches_count=0,
            carry_forward_source_type=None,
            carry_forward_source_label=None,
        )

        self.version_repository.clear_current_for_file(engagement_file.id)
        created_version = self.version_repository.create(new_version)
        self._sync_file_from_version(engagement_file, created_version)
        engagement_file.trial_balance_standardized_excel_name = None
        engagement_file.trial_balance_standardized_generated_at = None
        self.repository.save(engagement_file)

        self._attempt_carry_forward_for_new_version(engagement_file, created_version, previous_same_file_version)
        self._sync_file_from_version(engagement_file, created_version)
        self.repository.save(engagement_file)
        try:
            standard_model = self.get_trial_balance_standardized_model(engagement_file)
            self.working_adjustment_service.ensure_difference_entry(engagement_file, standard_model)
        except Exception:
            pass

        return engagement_file
