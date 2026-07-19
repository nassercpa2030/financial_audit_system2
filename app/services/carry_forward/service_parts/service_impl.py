from __future__ import annotations

from app.models.engagement_file import EngagementFile
from app.models.trial_balance_version import TrialBalanceVersion

from ..basics import CarryForwardBasicsMixin
from ..matching import CarryForwardMatchingMixin
from ..snapshot import CarryForwardSnapshotMixin
from ..suggestions import CarryForwardSuggestionsMixin
from .candidates import CarryForwardCandidateMixin
from .enrichment import CarryForwardEnrichmentMixin
from .matching import CarryForwardSelectionMixin
from .preview import CarryForwardPreviewMixin


class CarryForwardService(
    CarryForwardBasicsMixin,
    CarryForwardMatchingMixin,
    CarryForwardSnapshotMixin,
    CarryForwardSuggestionsMixin,
    CarryForwardCandidateMixin,
    CarryForwardPreviewMixin,
    CarryForwardSelectionMixin,
    CarryForwardEnrichmentMixin,
):
    def _attempt_carry_forward_for_new_version(
        self,
        engagement_file: EngagementFile,
        new_version: TrialBalanceVersion,
        previous_same_file_version: TrialBalanceVersion | None,
    ) -> None:
        candidate_versions = self._collect_candidate_versions(engagement_file, previous_same_file_version)
        if not candidate_versions:
            return

        preferred_source_version = previous_same_file_version or candidate_versions[0][0]
        current_rows, current_index = self._prepare_current_rows_for_carry_forward(
            engagement_file=engagement_file,
            new_version=new_version,
            source_version=preferred_source_version,
        )
        if not current_rows or not current_index:
            return

        best_tabs, best_source_type, best_source_label = self._select_best_tabs_from_candidates(
            engagement_file=engagement_file,
            previous_same_file_version=previous_same_file_version,
            candidate_versions=candidate_versions,
            current_index=current_index,
        )
        best_source_type, best_source_label = self._apply_memory_suggestions(
            engagement_file=engagement_file,
            current_rows=current_rows,
            best_tabs=best_tabs,
            best_source_type=best_source_type,
            best_source_label=best_source_label,
        )
        best_source_type, best_source_label = self._apply_rule_based_suggestions(
            current_rows=current_rows,
            best_tabs=best_tabs,
            best_source_type=best_source_type,
            best_source_label=best_source_label,
        )
        self._persist_best_tabs(
            new_version=new_version,
            best_tabs=best_tabs,
            best_source_type=best_source_type,
            best_source_label=best_source_label,
        )
        if best_tabs:
            self._sync_file_from_version(engagement_file, new_version)
