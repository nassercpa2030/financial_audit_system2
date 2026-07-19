from __future__ import annotations

from app.models.engagement_file import EngagementFile
from app.models.trial_balance_version import TrialBalanceVersion


class CarryForwardPreviewMixin:
    def _clear_carry_forward_state(self, version: TrialBalanceVersion) -> None:
        version.selected_sheet = None
        version.header_row_index = None
        version.mapping_json = None
        version.row_decisions_json = None
        version.account_tabs_json = None
        version.manual_rows_json = None
        version.auto_tab_matches_count = 0
        version.carry_forward_source_type = None
        version.carry_forward_source_label = None

    def _seed_new_version_from_source(
        self,
        *,
        new_version: TrialBalanceVersion,
        source_version: TrialBalanceVersion,
    ) -> None:
        new_version.selected_sheet = source_version.selected_sheet
        new_version.header_row_index = source_version.header_row_index
        new_version.mapping_json = source_version.mapping_json
        new_version.row_decisions_json = None
        new_version.account_tabs_json = None
        new_version.manual_rows_json = None
        new_version.auto_tab_matches_count = 0
        new_version.carry_forward_source_type = None
        new_version.carry_forward_source_label = None

    def _prepare_current_rows_for_carry_forward(
        self,
        *,
        engagement_file: EngagementFile,
        new_version: TrialBalanceVersion,
        source_version: TrialBalanceVersion,
    ) -> tuple[list[dict[str, str]], dict[str, dict[str, str]]] | tuple[None, None]:
        self._seed_new_version_from_source(new_version=new_version, source_version=source_version)
        self.version_repository.save(new_version)
        self._sync_file_from_version(engagement_file, new_version)
        preview = self.get_trial_balance_preview(engagement_file)
        if not preview or not preview.get('standardized_preview', {}).get('available'):
            self._clear_carry_forward_state(new_version)
            self.version_repository.save(new_version)
            return None, None

        current_rows = preview['standardized_preview']['standard_model']['rows']
        current_index = self._build_current_rows_lookup(current_rows)
        if not current_index:
            return None, None
        return current_rows, current_index
