from __future__ import annotations

from app.core.public_codes import build_public_code
from app.core.runtime_safety import managed_write, persist_entity
from app.models.engagement_file import EngagementFile
from app.models.system_registry import TechnicalChangeLog


def reopen_trial_balance_retention(service, engagement_file: EngagementFile, *, changed_by_label: str | None = None) -> EngagementFile:
    old_status = str(getattr(engagement_file, "file_status", "") or "")
    old_archive_status = str(getattr(engagement_file, "trial_balance_archive_status", "live") or "live")

    engagement_file.file_status = "in_progress"
    engagement_file.trial_balance_archive_status = "live"
    service.repository.session.add(engagement_file)
    service.repository.session.flush()

    change_rows = []
    if old_status != engagement_file.file_status:
        change_rows.append(TechnicalChangeLog(entity_name="engagement_files", entity_id=engagement_file.id, entity_public_code=engagement_file.public_code, action_key="reopen_archive", field_name="file_status", old_value=old_status, new_value=engagement_file.file_status, changed_by_label=changed_by_label))
    if old_archive_status != engagement_file.trial_balance_archive_status:
        change_rows.append(TechnicalChangeLog(entity_name="engagement_files", entity_id=engagement_file.id, entity_public_code=engagement_file.public_code, action_key="reopen_archive", field_name="trial_balance_archive_status", old_value=old_archive_status, new_value=engagement_file.trial_balance_archive_status, changed_by_label=changed_by_label))
    for row in change_rows:
        service.repository.session.add(row)
    service.repository.session.flush()
    for row in change_rows:
        if not row.public_code:
            row.public_code = build_public_code("CHG", row.id)

    with managed_write(service.repository.session, operation='file_service.reopen_trial_balance_retention'):
        return persist_entity(service.repository.session, engagement_file)
