from __future__ import annotations

from app.models.engagement_file import EngagementFile

from .retention_parts import archive_actions, reopen_actions


class FileServiceArchiveRetentionMixin:
    def archive_trial_balance_retention(self, engagement_file: EngagementFile, *, changed_by_label: str | None = None) -> EngagementFile:
        return archive_actions.archive_trial_balance_retention(self, engagement_file, changed_by_label=changed_by_label)

    def reopen_trial_balance_retention(self, engagement_file: EngagementFile, *, changed_by_label: str | None = None) -> EngagementFile:
        return reopen_actions.reopen_trial_balance_retention(self, engagement_file, changed_by_label=changed_by_label)
