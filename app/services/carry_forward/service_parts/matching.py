from __future__ import annotations

from app.models.engagement_file import EngagementFile
from app.models.trial_balance_version import TrialBalanceVersion


class CarryForwardSelectionMixin:
    def _select_best_tabs_from_candidates(
        self,
        *,
        engagement_file: EngagementFile,
        previous_same_file_version: TrialBalanceVersion | None,
        candidate_versions: list[tuple[TrialBalanceVersion, str]],
        current_index: dict[str, dict[str, str]],
    ) -> tuple[dict[str, dict[str, str]], str | None, str | None]:
        best_tabs: dict[str, dict[str, str]] = {}
        best_match_count = 0
        best_source_type: str | None = None
        best_source_label: str | None = None

        for candidate_version, source_label in candidate_versions:
            candidate_tabs = self._load_account_tabs(candidate_version.account_tabs_json)
            if not candidate_tabs:
                continue
            candidate_snapshot = self._build_version_standardized_snapshot(candidate_version)
            if not candidate_snapshot:
                continue
            suggested_tabs, matches = self._match_tabs_from_snapshot(
                current_index=current_index,
                candidate_snapshot=candidate_snapshot,
                candidate_tabs=candidate_tabs,
                allow_account_code_match=(
                    engagement_file.client_id is not None
                    and candidate_version.engagement_file is not None
                    and candidate_version.engagement_file.client_id == engagement_file.client_id
                ),
            )
            if matches > best_match_count:
                best_tabs = suggested_tabs
                best_match_count = matches
                best_source_type = (
                    'same_file'
                    if previous_same_file_version is not None and candidate_version.id == previous_same_file_version.id
                    else (
                        'same_client'
                        if candidate_version.engagement_file is not None and candidate_version.engagement_file.client_id == engagement_file.client_id
                        else 'global_knowledge'
                    )
                )
                best_source_label = source_label
        return best_tabs, best_source_type, best_source_label
