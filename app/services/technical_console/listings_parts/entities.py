from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import joinedload

from app.core.public_codes import build_public_code
from app.localization.display_labels import ARCHIVE_STATUS_LABELS, EXTERNAL_SYSTEM_LABELS, FRAMEWORK_LABELS, TAX_PROFILE_LABELS, human_label
from app.models.access_control import AuditTeam, Role, User
from app.models.client import Client
from app.models.classification_memory import ClassificationMemory
from app.models.engagement_file import EngagementFile
from app.models.standardized_account_memory import StandardizedAccountMemory
from app.models.system_registry import CodePrefixRegistry, TechnicalChangeLog
from app.models.trial_balance_version import TrialBalanceVersion


def list_roles(service) -> list[Role]:
    return service.session.scalars(select(Role).order_by(Role.id.asc())).all()


def list_users(service) -> list[dict[str, Any]]:
    users = service.session.scalars(select(User).options(joinedload(User.role), joinedload(User.team), joinedload(User.managed_team)).order_by(User.id.asc())).unique().all()
    return [{"id": item.id, "public_code": item.public_code or build_public_code("USR", item.id), "username": item.username, "full_name": item.full_name, "role_name": item.role.name_ar if item.role else "—", "team_name": item.team.name_ar if item.team else "—", "manager_team_name": item.managed_team.name_ar if item.managed_team else "—", "is_active": bool(item.is_active), "created_at": item.created_at} for item in users]


def list_teams(service) -> list[dict[str, Any]]:
    teams = service.session.scalars(select(AuditTeam).options(joinedload(AuditTeam.manager), joinedload(AuditTeam.members)).order_by(AuditTeam.id.asc())).unique().all()
    return [{"id": item.id, "public_code": item.public_code or build_public_code("TEM", item.id), "name_ar": item.name_ar, "manager_name": item.manager.full_name if item.manager else "—", "member_count": len(item.members or []), "member_names": "، ".join(member.full_name for member in item.members) if item.members else "—", "is_active": bool(item.is_active), "created_at": item.created_at} for item in teams]


def list_clients(service) -> list[dict[str, Any]]:
    clients = service.session.scalars(select(Client).options(joinedload(Client.audit_team), joinedload(Client.files)).order_by(Client.id.asc())).unique().all()
    return [{"id": item.id, "public_code": item.public_code or build_public_code("CLI", item.id), "name_ar": item.name_ar, "unified_number": item.unified_number, "team_name": item.audit_team.name_ar if item.audit_team else "—", "file_count": len(item.files or []), "is_active": bool(item.is_active), "created_at": item.created_at} for item in clients]


def list_files(service) -> list[dict[str, Any]]:
    files = service.session.scalars(select(EngagementFile).options(joinedload(EngagementFile.client), joinedload(EngagementFile.owner_team), joinedload(EngagementFile.created_by_user), joinedload(EngagementFile.trial_balance_versions)).order_by(EngagementFile.id.desc())).unique().all()
    return [{"id": item.id, "public_code": item.public_code or build_public_code("FIL", item.id), "client_name": item.client.name_ar if item.client else item.client_name, "file_label": item.client_name, "period_end": item.period_end, "fiscal_year_label": item.fiscal_year_label, "status": item.file_status, "team_name": item.owner_team.name_ar if item.owner_team else "—", "created_by": item.created_by_user.full_name if item.created_by_user else "—", "trial_balance_versions_count": len(item.trial_balance_versions or []), "framework_label": human_label(getattr(item, "reporting_framework", "SOCPA_IFRS"), FRAMEWORK_LABELS), "tax_profile_label": human_label(getattr(item, "tax_profile", "zakat"), TAX_PROFILE_LABELS), "external_system": human_label(getattr(item, "external_system", None), EXTERNAL_SYSTEM_LABELS), "progress_percent": int(getattr(item, "progress_percent", 0) or 0), "created_at": item.created_at} for item in files]


def list_trial_balance_versions(service) -> list[dict[str, Any]]:
    versions = service.session.scalars(select(TrialBalanceVersion).options(joinedload(TrialBalanceVersion.engagement_file)).order_by(TrialBalanceVersion.id.desc())).all()
    return [{"id": item.id, "public_code": item.public_code or build_public_code("TBL", item.id), "file_id": item.file_id, "file_code": item.engagement_file.public_code if item.engagement_file and item.engagement_file.public_code else build_public_code("FIL", item.file_id), "file_label": item.engagement_file.client_name if item.engagement_file else f"ملف #{item.file_id}", "version_number": item.version_number, "is_current": bool(item.is_current), "uploaded_at": item.uploaded_at, "sheet_name": item.selected_sheet or "—", "auto_tab_matches_count": item.auto_tab_matches_count, "carry_forward_source_label": item.carry_forward_source_label or "—"} for item in versions]


def list_classification_memory(service) -> list[dict[str, Any]]:
    rows = service.session.scalars(select(ClassificationMemory).options(joinedload(ClassificationMemory.client)).order_by(ClassificationMemory.updated_at.desc(), ClassificationMemory.id.desc())).all()
    return [{"id": item.id, "public_code": item.public_code or build_public_code("MEM", item.id), "normalized_account_name": item.normalized_account_name, "account_name_sample": item.account_name_sample or "—", "client_name": item.client.name_ar if item.client else "الذاكرة العامة", "classification_path_id": item.classification_path_id, "main_tab": item.main_tab, "sub_tab": item.sub_tab, "detail_tab": item.detail_tab, "usage_count": item.usage_count, "accepted_count": item.accepted_count, "corrected_count": item.corrected_count, "standard_code": service.resolve_standard_code(None, item.main_tab, item.sub_tab, item.detail_tab), "updated_at": item.updated_at} for item in rows]


def list_standardized_account_memory(service) -> list[dict[str, Any]]:
    rows = service.session.scalars(select(StandardizedAccountMemory).options(joinedload(StandardizedAccountMemory.client), joinedload(StandardizedAccountMemory.engagement_file), joinedload(StandardizedAccountMemory.trial_balance_version)).order_by(StandardizedAccountMemory.updated_at.desc(), StandardizedAccountMemory.id.desc())).all()
    return [{"id": item.id, "public_code": item.public_code or build_public_code("SAM", item.id), "client_name": item.client.name_ar if item.client else "الذاكرة العامة", "file_code": item.engagement_file.public_code if item.engagement_file and item.engagement_file.public_code else (build_public_code("FIL", item.file_id) if item.file_id else "—"), "version_code": item.trial_balance_version.public_code if item.trial_balance_version and item.trial_balance_version.public_code else (build_public_code("TBL", item.trial_balance_version_id) if item.trial_balance_version_id else "—"), "account_name_sample": item.account_name_sample or "—", "account_code_sample": item.account_code_sample or "—", "normalized_account_name": item.normalized_account_name, "statement_tab": item.statement_tab, "main_tab": item.main_tab, "sub_tab": item.sub_tab, "detail_tab": item.detail_tab, "classification_path_id": item.classification_path_id, "accepted_count": item.accepted_count, "usage_count": item.usage_count, "is_confirmed": bool(item.is_confirmed), "source_json_name": item.source_json_name or "—", "updated_at": item.updated_at} for item in rows]


def list_archived_files(service) -> list[dict[str, Any]]:
    rows = service.session.scalars(select(EngagementFile).options(joinedload(EngagementFile.client), joinedload(EngagementFile.trial_balance_versions)).where(EngagementFile.trial_balance_archive_status == "archived").order_by(EngagementFile.trial_balance_archived_at.desc(), EngagementFile.id.desc())).unique().all()
    return [{"id": item.id, "public_code": item.public_code or build_public_code("FIL", item.id), "client_name": item.client.name_ar if item.client else item.client_name, "archived_at": item.trial_balance_archived_at, "manifest_name": item.trial_balance_archive_manifest_name or "—", "final_json_name": item.trial_balance_final_json_name or "—", "supporting_archive_name": item.trial_balance_supporting_archive_name or "—", "retained_versions_count": item.trial_balance_retained_versions_count or 0, "archive_status": item.trial_balance_archive_status or "live", "archive_status_label": human_label(item.trial_balance_archive_status or "live", ARCHIVE_STATUS_LABELS)} for item in rows]


def list_prefix_registry(service) -> list[dict[str, Any]]:
    rows = service.session.scalars(select(CodePrefixRegistry).order_by(CodePrefixRegistry.domain_key.asc(), CodePrefixRegistry.entity_name.asc())).all()
    return [{"id": item.id, "public_code": build_public_code("PFX", item.id), "domain_key": item.domain_key, "entity_name": item.entity_name, "prefix": item.prefix, "description": item.description or "—", "is_active": bool(item.is_active)} for item in rows]


def list_change_logs(service, limit: int = 200) -> list[dict[str, Any]]:
    rows = service.session.scalars(select(TechnicalChangeLog).order_by(TechnicalChangeLog.id.desc()).limit(limit)).all()
    return [{"id": item.id, "public_code": item.public_code or build_public_code("CHG", item.id), "entity_name": item.entity_name, "entity_id": item.entity_id, "entity_public_code": item.entity_public_code or "—", "action_key": item.action_key, "field_name": item.field_name, "old_value": item.old_value or "—", "new_value": item.new_value or "—", "changed_by_label": item.changed_by_label or "النظام", "created_at": item.created_at} for item in rows]
