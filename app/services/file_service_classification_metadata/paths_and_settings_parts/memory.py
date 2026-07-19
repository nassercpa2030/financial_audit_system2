from __future__ import annotations


class ClassificationMemorySummaryMixin:
    def get_classification_memory_summary(self, engagement_file) -> dict[str, int]:
        tabs_with_meta = self._load_account_tabs_with_metadata(engagement_file.trial_balance_account_tabs_json)
        suggested_rows = sum(1 for payload in tabs_with_meta.values() if str(payload.get('suggestion_source') or '').strip())
        client_entries = self.classification_memory_repository.count_for_client(engagement_file.client_id) if engagement_file.client_id else 0
        global_entries = self.classification_memory_repository.count_for_client(None)
        return {
            'suggested_rows': suggested_rows,
            'client_entries': client_entries,
            'global_entries': global_entries,
        }
