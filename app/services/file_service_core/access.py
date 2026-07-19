from __future__ import annotations

from datetime import date, datetime

from app.models.access_control import User
from app.models.engagement_file import EngagementFile


class FileServiceCoreAccessMixin:
    def list_files(self, current_user: User | None = None) -> list[EngagementFile]:
        return list(self.repository.list_visible_for_user(current_user))

    def get_file(self, file_id: int) -> EngagementFile | None:
        return self.repository.get_by_id(file_id)

    def set_file_comparison_visibility(self, engagement_file: EngagementFile, *, enabled: bool) -> EngagementFile:
        engagement_file.show_comparative_columns = bool(enabled)
        return self.repository.save(engagement_file)

    def set_file_reporting_profile(
        self,
        engagement_file: EngagementFile,
        *,
        country_code: str | None = None,
        reporting_framework: str | None = None,
        tax_profile: str | None = None,
        retained_earnings_method: str | None = None,
        report_language: str | None = None,
        system_language: str | None = None,
        zakat_period_mode: str | None = None,
        zakat_period_start_override: date | None = None,
        external_system: str | None = None,
        external_reference_type: str | None = None,
        external_reference_id: str | None = None,
        external_service_type: str | None = None,
        external_sync_status: str | None = None,
        progress_percent: int | None = None,
    ) -> EngagementFile:
        if country_code is not None:
            engagement_file.country_code = (country_code or 'SA').strip() or 'SA'
        if reporting_framework is not None:
            engagement_file.reporting_framework = (reporting_framework or 'SOCPA_IFRS').strip() or 'SOCPA_IFRS'
        if tax_profile is not None:
            engagement_file.tax_profile = (tax_profile or 'zakat').strip() or 'zakat'
        if retained_earnings_method is not None:
            engagement_file.retained_earnings_method = (retained_earnings_method or 'after_zakat_direct').strip() or 'after_zakat_direct'
        if report_language is not None:
            engagement_file.report_language = (report_language or 'ar').strip() or 'ar'
        if system_language is not None:
            engagement_file.system_language = (system_language or 'ar').strip() or 'ar'
        if zakat_period_mode is not None:
            engagement_file.zakat_period_mode = (zakat_period_mode or 'normal').strip() or 'normal'
        if zakat_period_start_override is not None or zakat_period_mode in {'normal', 'extended', 'short'}:
            engagement_file.zakat_period_start_override = zakat_period_start_override
        if external_system is not None:
            engagement_file.external_system = (external_system or '').strip() or None
        if external_reference_type is not None:
            engagement_file.external_reference_type = (external_reference_type or '').strip() or None
        if external_reference_id is not None:
            engagement_file.external_reference_id = (external_reference_id or '').strip() or None
        if external_service_type is not None:
            engagement_file.external_service_type = (external_service_type or '').strip() or None
        external_touch = False
        if external_sync_status is not None:
            engagement_file.external_sync_status = (external_sync_status or 'draft').strip() or 'draft'
            external_touch = True
        if progress_percent is not None:
            try:
                engagement_file.progress_percent = max(0, min(100, int(progress_percent)))
            except Exception:
                engagement_file.progress_percent = engagement_file.progress_percent or 0
        if any(value is not None for value in [external_system, external_reference_type, external_reference_id, external_service_type]):
            external_touch = True
        if external_touch:
            engagement_file.external_last_sync_at = datetime.utcnow()
        return self.repository.save(engagement_file)

    def can_view_file(self, current_user: User | None, engagement_file: EngagementFile) -> bool:
        if current_user is None:
            return False
        if current_user.organization_id is not None and engagement_file.organization_id is not None and engagement_file.organization_id != current_user.organization_id:
            return False
        role_code = current_user.role.code if current_user.role else ""
        if role_code == "system_admin":
            return True
        if role_code == "reviewer":
            return engagement_file.created_by_user_id == current_user.id
        if current_user.team_id is None:
            return False
        return engagement_file.owner_team_id == current_user.team_id

    def get_language_options(self) -> list[tuple[str, str]]:
        return [("ar", "العربية"), ("en", "English")]

    def get_status_options(self) -> list[tuple[str, str]]:
        return [
            ("draft", "مسودة أولية"),
            ("in_progress", "قيد العمل"),
            ("under_review", "تحت المراجعة"),
            ("closed", "مغلق"),
        ]

    def get_create_form_defaults(self) -> dict[str, object]:
        return {
            "client_id": "",
            "period_end": "",
            "fiscal_year_label": "",
            "file_status": "draft",
            "report_language": "ar",
            "system_language": "ar",
            "external_reference": "",
            "reviewer_name": "",
            "audit_manager_name": "",
            "notes_summary": "",
            "external_system": "",
            "external_reference_type": "",
            "external_reference_id": "",
            "external_service_type": "external_audit",
            "external_sync_status": "draft",
            "progress_percent": 0,
        }
