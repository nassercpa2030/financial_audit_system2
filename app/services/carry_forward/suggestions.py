from __future__ import annotations

from app.models.engagement_file import EngagementFile

from .suggestion_parts import (
    get_rule_based_tab_suggestion_deprecated,
    infer_runtime_account_tab_suggestion_deprecated,
)


class CarryForwardSuggestionsMixin:
    def _get_rule_based_tab_suggestion_DEPRECATED(self, account_name: str) -> dict[str, str] | None:
        return get_rule_based_tab_suggestion_deprecated(self, account_name)

    def _infer_runtime_account_tab_suggestion_DEPRECATED(
        self,
        *,
        engagement_file: EngagementFile,
        account_name: str,
        account_code: str,
    ) -> dict[str, str] | None:
        return infer_runtime_account_tab_suggestion_deprecated(
            self,
            engagement_file=engagement_file,
            account_name=account_name,
            account_code=account_code,
        )
