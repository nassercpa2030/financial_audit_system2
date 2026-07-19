from __future__ import annotations

from app.models.engagement_file import EngagementFile
from app.models.trial_balance_version import TrialBalanceVersion


class CarryForwardCandidateMixin:
    def _collect_candidate_versions(
        self,
        engagement_file: EngagementFile,
        previous_same_file_version: TrialBalanceVersion | None,
    ) -> list[tuple[TrialBalanceVersion, str]]:
        candidate_versions: list[tuple[TrialBalanceVersion, str]] = []
        if previous_same_file_version is not None:
            candidate_versions.append((previous_same_file_version, 'النسخة السابقة داخل نفس الملف'))

        client_id = engagement_file.client_id
        seen_version_ids: set[int] = {version.id for version, _ in candidate_versions}
        if client_id:
            client_versions = self.version_repository.list_latest_versions_for_client(
                client_id,
                exclude_file_id=engagement_file.id,
                limit=20,
            )
            for version in client_versions:
                if version.id in seen_version_ids:
                    continue
                candidate_versions.append((version, self._format_client_carry_forward_label(version)))
                seen_version_ids.add(version.id)

        global_versions = self.version_repository.list_recent_versions_global(
            exclude_file_id=engagement_file.id,
            limit=40,
        )
        for version in global_versions:
            if version.id in seen_version_ids:
                continue
            candidate_versions.append((version, self._format_global_carry_forward_label(version)))
            seen_version_ids.add(version.id)
        return candidate_versions
