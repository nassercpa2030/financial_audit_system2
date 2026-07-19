from __future__ import annotations


def get_tab_counts(service) -> dict[str, int]:
    return {
        "definitions": len(service.list_definition_lines()),
        "users": len(service.list_users()),
        "teams": len(service.list_teams()),
        "clients": len(service.list_clients()),
        "files": len(service.list_files()),
        "versions": len(service.list_trial_balance_versions()),
        "mappings": len(service.list_classification_memory()),
        "standardized_memory": len(service.list_standardized_account_memory()),
        "archives": len(service.list_archived_files()),
        "standards": len(service.list_standards()),
        "prefixes": len(service.list_prefix_registry()),
        "changes": len(service.list_change_logs()),
    }
