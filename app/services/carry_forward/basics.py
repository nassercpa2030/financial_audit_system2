from __future__ import annotations

from app.models.engagement_file import EngagementFile
from app.models.trial_balance_version import TrialBalanceVersion


class CarryForwardBasicsMixin:
    def __init__(self, file_service) -> None:
        self.file_service = file_service

    def __getattr__(self, name):
        return getattr(self.file_service, name)

    def get_current_version_carry_forward_summary(self, engagement_file: EngagementFile) -> str | None:
        version = self.version_repository.get_current_for_file(engagement_file.id)
        if version is None or version.version_number <= 1:
            return None
        if version.auto_tab_matches_count:
            source_label = (version.carry_forward_source_label or '').strip()
            if source_label:
                return f"تمت تعبئة {version.auto_tab_matches_count} تبويبًا تلقائيًا بالاعتماد على {source_label}."
            return f"تمت تعبئة {version.auto_tab_matches_count} تبويبًا تلقائيًا من تبويبات سابقة محفوظة."
        return "هذه نسخة جديدة محفوظة، ولم يجد النظام تبويبات سابقة مناسبة للنقل التلقائي."

    def _format_client_carry_forward_label(self, version: TrialBalanceVersion) -> str:
        client_name = ''
        fiscal_year_label = ''
        file_id = version.file_id
        if version.engagement_file is not None:
            client_name = (version.engagement_file.client.name_ar if version.engagement_file.client else '') or (version.engagement_file.client_name or '')
            fiscal_year_label = version.engagement_file.fiscal_year_label or ''
            file_id = version.engagement_file.id
        base_label = "ملف سابق لنفس العميل"
        details = " - ".join(part for part in [client_name.strip(), fiscal_year_label.strip(), f"ملف #{file_id}", f"V{version.version_number}"] if part)
        return f"{base_label} ({details})" if details else base_label

    def _format_global_carry_forward_label(self, version: TrialBalanceVersion) -> str:
        client_name = ''
        fiscal_year_label = ''
        file_id = version.file_id
        if version.engagement_file is not None:
            client_name = (version.engagement_file.client.name_ar if version.engagement_file.client else '') or (version.engagement_file.client_name or '')
            fiscal_year_label = version.engagement_file.fiscal_year_label or ''
            file_id = version.engagement_file.id
        base_label = "قاعدة المعرفة العامة من ملفات سابقة"
        details = " - ".join(part for part in [client_name.strip(), fiscal_year_label.strip(), f"ملف #{file_id}", f"V{version.version_number}"] if part)
        return f"{base_label} ({details})" if details else base_label
