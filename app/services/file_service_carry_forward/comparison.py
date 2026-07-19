"""Opening balance comparison logic extracted from FileServiceCarryForwardMixin."""
from __future__ import annotations

from .comparison_parts.opening_balance import CarryForwardOpeningBalanceMixin


class CarryForwardComparisonMixin(CarryForwardOpeningBalanceMixin):
    """Compatibility wrapper for carry-forward comparison helpers."""
