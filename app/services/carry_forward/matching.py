from __future__ import annotations

from typing import Any


class CarryForwardMatchingMixin:
    def _build_current_rows_lookup(self, current_rows: list[dict[str, Any]]) -> dict[str, dict[str, str]]:
        lookup: dict[str, dict[str, str]] = {'name': {}, 'code': {}}
        for row in current_rows:
            row_uid = str(row.get('row_uid') or '').strip()
            if not row_uid:
                continue
            normalized_name = self.classification_service.normalize_account_lookup_name(str(row.get('account_name') or row.get('account_display') or ''))
            if normalized_name and normalized_name not in lookup['name']:
                lookup['name'][normalized_name] = row_uid
            normalized_code = self.classification_service.normalize_account_code_lookup(str(row.get('account_code') or ''))
            if normalized_code and normalized_code not in lookup['code']:
                lookup['code'][normalized_code] = row_uid
        return lookup

    def _match_tabs_from_snapshot(
        self,
        *,
        current_index: dict[str, dict[str, str]],
        candidate_snapshot: dict[str, dict[str, str]],
        candidate_tabs: dict[str, dict[str, str]],
        allow_account_code_match: bool,
    ) -> tuple[dict[str, dict[str, str]], int]:
        suggested_tabs: dict[str, dict[str, str]] = {}
        matches = 0
        used_current_rows: set[str] = set()

        for normalized_name, payload in candidate_snapshot.get('name', {}).items():
            current_row_uid = current_index['name'].get(normalized_name)
            candidate_row_uid = payload.get('row_uid')
            if not current_row_uid or not candidate_row_uid or current_row_uid in used_current_rows:
                continue
            tab_info = candidate_tabs.get(candidate_row_uid)
            if not tab_info:
                continue
            suggested_tabs[current_row_uid] = self._normalize_account_tab_payload({
                'statement_tab': str(tab_info.get('statement_tab') or ''),
                'main_tab': str(tab_info.get('main_tab') or 'غير مبوب'),
                'sub_tab': str(tab_info.get('sub_tab') or 'غير محدد'),
                'detail_tab': str(tab_info.get('detail_tab') or 'غير محدد'),
                'suggestion_source': 'carry_forward',
                'suggestion_source_label': str(tab_info.get('suggestion_source_label') or ''),
                'suggestion_confidence': 'عالٍ',
            })
            used_current_rows.add(current_row_uid)
            matches += 1

        if allow_account_code_match:
            for normalized_code, payload in candidate_snapshot.get('code', {}).items():
                current_row_uid = current_index['code'].get(normalized_code)
                candidate_row_uid = payload.get('row_uid')
                if not current_row_uid or not candidate_row_uid or current_row_uid in used_current_rows:
                    continue
                tab_info = candidate_tabs.get(candidate_row_uid)
                if not tab_info:
                    continue
                suggested_tabs[current_row_uid] = self._normalize_account_tab_payload({
                    'statement_tab': str(tab_info.get('statement_tab') or ''),
                    'main_tab': str(tab_info.get('main_tab') or 'غير مبوب'),
                    'sub_tab': str(tab_info.get('sub_tab') or 'غير محدد'),
                    'detail_tab': str(tab_info.get('detail_tab') or 'غير محدد'),
                    'suggestion_source': 'carry_forward',
                    'suggestion_source_label': str(tab_info.get('suggestion_source_label') or ''),
                    'suggestion_confidence': 'عالٍ',
                })
                used_current_rows.add(current_row_uid)
                matches += 1

        return suggested_tabs, matches
