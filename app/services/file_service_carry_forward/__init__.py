"""file_service_carry_forward sub-package — split from monolithic mixin."""
from __future__ import annotations

from app.services.file_service_carry_forward.comparison import CarryForwardComparisonMixin
from app.services.file_service_carry_forward.delegation import CarryForwardDelegationMixin


class FileServiceCarryForwardMixin(CarryForwardDelegationMixin, CarryForwardComparisonMixin):
    """Composite mixin assembled from focused sub-modules."""
    pass


__all__ = ["FileServiceCarryForwardMixin"]
