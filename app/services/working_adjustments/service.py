from __future__ import annotations

from .base import WorkingAdjustmentBaseMixin
from .difference_entries import WorkingAdjustmentDifferenceEntriesMixin
from .exports import WorkingAdjustmentExportsMixin
from .impacts import WorkingAdjustmentImpactsMixin


class WorkingAdjustmentService(
    WorkingAdjustmentDifferenceEntriesMixin,
    WorkingAdjustmentImpactsMixin,
    WorkingAdjustmentExportsMixin,
    WorkingAdjustmentBaseMixin,
):
    pass
