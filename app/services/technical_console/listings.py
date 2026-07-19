from __future__ import annotations

from typing import Any

from .listings_parts import counts, entities, summary


class TechnicalConsoleListingsMixin:
    def get_summary_cards(self) -> list[dict[str, Any]]:
        return summary.get_summary_cards(self)

    def list_roles(self):
        return entities.list_roles(self)

    def list_users(self) -> list[dict[str, Any]]:
        return entities.list_users(self)

    def list_teams(self) -> list[dict[str, Any]]:
        return entities.list_teams(self)

    def list_clients(self) -> list[dict[str, Any]]:
        return entities.list_clients(self)

    def list_files(self) -> list[dict[str, Any]]:
        return entities.list_files(self)

    def list_trial_balance_versions(self) -> list[dict[str, Any]]:
        return entities.list_trial_balance_versions(self)

    def list_classification_memory(self) -> list[dict[str, Any]]:
        return entities.list_classification_memory(self)

    def list_standardized_account_memory(self) -> list[dict[str, Any]]:
        return entities.list_standardized_account_memory(self)

    def list_archived_files(self) -> list[dict[str, Any]]:
        return entities.list_archived_files(self)

    def list_prefix_registry(self) -> list[dict[str, Any]]:
        return entities.list_prefix_registry(self)

    def list_change_logs(self, limit: int = 200) -> list[dict[str, Any]]:
        return entities.list_change_logs(self, limit=limit)

    def get_tab_counts(self) -> dict[str, int]:
        return counts.get_tab_counts(self)
