from __future__ import annotations

from typing import Any


class ClassificationSettingsMixin:
    def get_classification_settings_context(self) -> dict[str, Any]:
        all_paths = self._list_all_classification_paths()
        active_paths = [item for item in all_paths if bool(item.is_active)]
        statement_options = self.get_account_statement_options()
        main_map = self.get_account_main_tab_map()
        sub_map = self.get_account_sub_tab_map()
        detail_map = self.get_account_detail_tab_map()
        paths_payload = [
            {
                'id': item.id,
                'public_code': item.public_code,
                'statement_name': item.statement_name,
                'main_tab': item.main_tab,
                'sub_tab': item.sub_tab,
                'detail_tab': item.detail_tab,
                'sort_order': item.sort_order,
                'is_active': item.is_active,
            }
            for item in all_paths
        ]
        hierarchy: dict[str, dict[str, dict[str, list[str]]]] = {}
        for item in active_paths:
            statement_bucket = hierarchy.setdefault(item.statement_name, {})
            main_bucket = statement_bucket.setdefault(item.main_tab, {})
            detail_list = main_bucket.setdefault(item.sub_tab, [])
            if item.detail_tab not in detail_list:
                detail_list.append(item.detail_tab)
        return {
            'statement_options': statement_options,
            'main_map': main_map,
            'sub_map': sub_map,
            'detail_map': detail_map,
            'paths': paths_payload,
            'hierarchy': hierarchy,
            'summary': {
                'all_count': len(all_paths),
                'active_count': len(active_paths),
                'inactive_count': len([item for item in all_paths if not item.is_active]),
                'statement_count': len(hierarchy),
            },
        }
