from __future__ import annotations

from app.services.validation.readiness_service import ReadinessService
from app.services.validation.trial_balance_validation_service import TrialBalanceValidationService

from .builder import StandardizedModelBuilderMixin
from .preliminary import StandardizedModelPreliminaryMixin
from .utils import StandardizedModelUtilsMixin


class StandardizedModelService(
    StandardizedModelBuilderMixin,
    StandardizedModelPreliminaryMixin,
    StandardizedModelUtilsMixin,
):
    def __init__(self, file_service) -> None:
        self.file_service = file_service
        self.readiness_service = ReadinessService()
        self.trial_balance_validation_service = TrialBalanceValidationService()

    def __getattr__(self, name):
        return getattr(self.file_service, name)

    @staticmethod
    def _normalize_classification_filter_source(value: str | None) -> str:
        clean = str(value or "").strip().lower()
        if clean in {"imported", "imported_new", "imported_excel", "excel_roundtrip"}:
            return "imported"
        if clean in {"manual", "manual_include", "manual_exclude"}:
            return "manual"
        if clean in {"system", "system_memory", "classification_memory", "rule_based", "suggested_system"}:
            return "system"
        return clean
