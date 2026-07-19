from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .cache_paths import TrialBalanceCachePathsMixin


class TrialBalanceCacheIOMixin(TrialBalanceCachePathsMixin):
    def _invalidate_trial_balance_cache(self, engagement_file) -> None:
        for cache_path in (self._standard_model_cache_path(engagement_file), self._workspace_cache_path(engagement_file)):
            try:
                cache_path.unlink(missing_ok=True)
            except Exception:
                pass

    def _load_json_cache(self, cache_path: Path) -> dict[str, Any] | None:
        if not cache_path.exists():
            return None
        try:
            payload = json.loads(cache_path.read_text(encoding="utf-8"))
        except Exception:
            return None
        return payload if isinstance(payload, dict) else None

    def _save_json_cache(self, cache_path: Path, payload: dict[str, Any]) -> None:
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        cache_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
