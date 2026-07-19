"""classification sub-package — split from monolithic ClassificationService."""
from __future__ import annotations

from app.services.classification.normalization import NormalizationMixin
from app.services.classification.rules import RuleBasedSuggestionMixin
from app.services.classification.memory import MemorySuggestionMixin


class ClassificationService(NormalizationMixin, RuleBasedSuggestionMixin, MemorySuggestionMixin):
    """خدمة مستقلة لاقتراح التبويب وقت التشغيل وتطبيع أسماء الحسابات."""

    def __init__(self, file_service) -> None:
        self.file_service = file_service

    def __getattr__(self, name):
        return getattr(self.file_service, name)


__all__ = ["ClassificationService"]
