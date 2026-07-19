from .canonicalization import ClassificationCanonicalizationMixin
from .mapping_fields import ClassificationMappingFieldsMixin
from .options import ClassificationOptionMapsMixin


class ClassificationNormalizationMixin(
    ClassificationCanonicalizationMixin,
    ClassificationMappingFieldsMixin,
    ClassificationOptionMapsMixin,
):
    pass


__all__ = ["ClassificationNormalizationMixin"]
