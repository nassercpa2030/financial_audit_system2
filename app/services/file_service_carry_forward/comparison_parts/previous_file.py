from __future__ import annotations

from app.models.engagement_file import EngagementFile


class CarryForwardPreviousFileMixin:
    def find_previous_closed_file(self, engagement_file: EngagementFile) -> EngagementFile | None:
        if engagement_file.client_id is None or engagement_file.period_end is None:
            return None
        files = list(self.repository.list_by_client_id(engagement_file.client_id, organization_id=engagement_file.organization_id))
        candidates = [
            item for item in files
            if item.id != engagement_file.id
            and str(getattr(item, "file_status", "") or "") == "closed"
            and getattr(item, "period_end", None) is not None
            and item.period_end < engagement_file.period_end
        ]
        if not candidates:
            return None
        target_year = engagement_file.period_end.year - 1
        same_year = [item for item in candidates if item.period_end.year == target_year]
        pool = same_year or candidates
        return max(pool, key=lambda item: (item.period_end, item.id))
