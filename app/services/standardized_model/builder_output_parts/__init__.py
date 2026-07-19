from .assembly import StandardizedModelOutputAssemblyMixin
from .grouping import StandardizedModelOutputGroupingMixin
from .row_views import StandardizedModelOutputRowsMixin


class StandardizedModelBuilderOutputsMixin(
    StandardizedModelOutputAssemblyMixin,
    StandardizedModelOutputGroupingMixin,
    StandardizedModelOutputRowsMixin,
):
    pass


__all__ = ["StandardizedModelBuilderOutputsMixin"]
