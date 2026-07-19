from __future__ import annotations

from .cache_and_preview_parts.workspace_cache import TrialBalanceWorkspaceCacheMixin


class TrialBalanceCacheAndPreviewMixin(TrialBalanceWorkspaceCacheMixin):
    """Compatibility wrapper for trial balance cache, preview, and workspace helpers."""
