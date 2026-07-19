from __future__ import annotations

from .learning import ClassificationLearningMixin
from .normalization import ClassificationNormalizationMixin
from .paths_and_settings import ClassificationPathsAndSettingsMixin


class FileServiceClassificationMetadataMixin(
    ClassificationLearningMixin,
    ClassificationNormalizationMixin,
    ClassificationPathsAndSettingsMixin,
):
    pass
