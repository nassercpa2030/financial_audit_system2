"""Compatibility mixin wrapper for trial balance mapping support."""
from __future__ import annotations

from app.services.file_service_trial_balance_ops.mapping_support_parts.imported_tabs import _apply_uploaded_tab_columns
from app.services.file_service_trial_balance_ops.mapping_support_parts.normalization import (
    _load_account_tabs,
    _load_account_tabs_with_metadata,
    _load_mapping,
    _normalize_account_tab_payload,
    _normalize_imported_tab_label,
)
from app.services.file_service_trial_balance_ops.mapping_support_parts.persistence import (
    save_trial_balance_account_tabs,
    save_trial_balance_mapping,
    save_trial_balance_structure,
)


class TrialBalanceMappingSupportMixin:
    _normalize_imported_tab_label = _normalize_imported_tab_label
    _apply_uploaded_tab_columns = _apply_uploaded_tab_columns
    _load_mapping = _load_mapping
    _normalize_account_tab_payload = _normalize_account_tab_payload
    _load_account_tabs_with_metadata = _load_account_tabs_with_metadata
    _load_account_tabs = _load_account_tabs
    save_trial_balance_structure = save_trial_balance_structure
    save_trial_balance_mapping = save_trial_balance_mapping
    save_trial_balance_account_tabs = save_trial_balance_account_tabs
