from .normalization import StandardizedModelRowNormalizationMixin
from .preparation import StandardizedModelRowPreparationMixin
from .source_items import StandardizedModelSourceItemsMixin
from .tabs import StandardizedModelRowTabsMixin


class StandardizedModelBuilderRowsMixin(
    StandardizedModelRowNormalizationMixin,
    StandardizedModelRowPreparationMixin,
    StandardizedModelSourceItemsMixin,
    StandardizedModelRowTabsMixin,
):
    pass


__all__ = ["StandardizedModelBuilderRowsMixin"]
