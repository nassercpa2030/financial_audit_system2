from __future__ import annotations

from .standardized_model import TrialBalanceStandardizedModelMixin


class TrialBalanceWorkspaceCacheMixin(TrialBalanceStandardizedModelMixin):
    def get_statements_workspace(self, engagement_file):
        cached_workspace = self._load_json_cache(self._workspace_cache_path(engagement_file))
        if cached_workspace is not None:
            return cached_workspace
        standard_model = self.get_trial_balance_standardized_model(engagement_file)
        workspace = self.statements_workspace_builder.build(engagement_file, standard_model)
        if isinstance(workspace, dict) and workspace:
            self._save_json_cache(self._workspace_cache_path(engagement_file), workspace)
        return workspace
