"""mapping sub-package — split from monolithic MappingService."""
from __future__ import annotations

from app.services.mapping.suggestions import MappingSuggestionsMixin
from app.services.mapping.preview import MappingPreviewMixin


class MappingService(MappingSuggestionsMixin, MappingPreviewMixin):
    """خدمة مستقلة لاقتراح ربط الأعمدة وبناء معاينة الربط."""
    pass


__all__ = ["MappingService"]
