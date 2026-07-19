from __future__ import annotations

from pathlib import Path

from app.core.settings import settings


class TrialBalanceCachePathsMixin:
    def _cache_dir_for_file(self, engagement_file) -> Path:
        cache_dir = Path(settings.UPLOADS_DIR) / "tb_standardized" / f"file_{engagement_file.id}"
        cache_dir.mkdir(parents=True, exist_ok=True)
        return cache_dir

    def _standard_model_cache_path(self, engagement_file) -> Path:
        return self._cache_dir_for_file(engagement_file) / "trial_balance_standardized_full.json"

    def _workspace_cache_path(self, engagement_file) -> Path:
        return self._cache_dir_for_file(engagement_file) / "statements_workspace_cache.json"
