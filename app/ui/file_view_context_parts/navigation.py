from __future__ import annotations

from app.models.engagement_file import EngagementFile
from app.ui.file_navigation import FILE_NAV_ITEMS, build_file_subpage_url


def _build_navigation(
    engagement_file: EngagementFile,
    *,
    active_subpage: str,
    safe_initial_tab: str,
    safe_standardized_tab: str,
    selected_sheet_name: str | None,
    header_row_number: int | None,
):
    navigation = []
    current_group = None
    current_item = None
    current_sheet_name = selected_sheet_name or engagement_file.trial_balance_selected_sheet
    current_header_row = header_row_number
    if current_header_row is None and engagement_file.trial_balance_header_row_index is not None:
        current_header_row = int(engagement_file.trial_balance_header_row_index) + 1

    for group in FILE_NAV_ITEMS:
        group_copy = {k: v for k, v in group.items() if k != 'children'}
        group_children = []
        group_active = False
        for child in group['children']:
            child_initial_tab = child.get('initial_tab') or safe_initial_tab
            child_standardized_tab = child.get('standardized_tab') or safe_standardized_tab
            child_copy = dict(child)
            child_copy['url'] = build_file_subpage_url(
                engagement_file.id,
                child['key'],
                sheet_name=current_sheet_name,
                header_row_number=current_header_row,
                initial_tab=child_initial_tab,
                standardized_tab=child_standardized_tab,
            )
            child_copy['active'] = child['key'] == active_subpage
            if child_copy['active']:
                group_active = True
                current_group = group_copy
                current_item = child_copy
            group_children.append(child_copy)
        group_copy['children'] = group_children
        group_copy['active'] = group_active
        navigation.append(group_copy)
    return navigation, current_group, current_item
