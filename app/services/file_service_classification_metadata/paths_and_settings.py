from __future__ import annotations

from .paths_and_settings_parts import (
    ClassificationMemorySummaryMixin,
    ClassificationPathRepositoryMixin,
    ClassificationSettingsMixin,
)


class ClassificationPathsAndSettingsMixin(
    ClassificationMemorySummaryMixin,
    ClassificationPathRepositoryMixin,
    ClassificationSettingsMixin,
):
    pass
