"""Delegation helpers for carry-forward and classification proxying."""
from __future__ import annotations

from app.models.engagement_file import EngagementFile
from app.models.trial_balance_version import TrialBalanceVersion


class CarryForwardDelegationMixin:
    """Thin delegation methods that proxy to carry_forward_service and classification_service."""

    def get_current_version_carry_forward_summary(self, engagement_file: EngagementFile) -> str | None:
        return self.carry_forward_service.get_current_version_carry_forward_summary(engagement_file)

    def _attempt_carry_forward_for_new_version(
        self,
        engagement_file: EngagementFile,
        new_version: TrialBalanceVersion,
        previous_same_file_version: TrialBalanceVersion | None,
    ) -> None:
        self.carry_forward_service._attempt_carry_forward_for_new_version(engagement_file, new_version, previous_same_file_version)

    def _normalize_account_lookup_name(self, value: str) -> str:
        return self.classification_service.normalize_account_lookup_name(value)

    def _normalize_account_code_lookup(self, value: str) -> str:
        return self.classification_service.normalize_account_code_lookup(value)

    def _infer_statement_from_main_tab(self, main_tab: str) -> str:
        return self.classification_service.infer_statement_from_main_tab(main_tab)

    def _get_rule_based_tab_suggestion(self, account_name: str) -> dict[str, str] | None:
        return self.classification_service.get_rule_based_tab_suggestion(account_name)

    def _infer_runtime_account_tab_suggestion(
        self,
        *,
        engagement_file: EngagementFile,
        account_name: str,
        account_code: str,
    ) -> dict[str, str] | None:
        return self.classification_service.infer_runtime_account_tab_suggestion(
            engagement_file=engagement_file,
            account_name=account_name,
            account_code=account_code,
        )
