from __future__ import annotations

import json

from app.models.engagement_file import EngagementFile


def infer_runtime_account_tab_suggestion_deprecated(
    service,
    *,
    engagement_file: EngagementFile,
    account_name: str,
    account_code: str,
) -> dict[str, str] | None:
    normalized_name = service.classification_service.normalize_account_lookup_name(account_name)
    normalized_code = service.classification_service.normalize_account_code_lookup(account_code)
    memory_entry = None
    if normalized_name:
        memory_entry = service.classification_memory_repository.get_best_match(
            normalized_name,
            client_id=engagement_file.client_id,
        )
    if memory_entry is not None:
        confidence = 'متوسط'
        if int(memory_entry.accepted_count or 0) >= 3 or int(memory_entry.usage_count or 0) >= 5:
            confidence = 'عالٍ'
        elif int(memory_entry.corrected_count or 0) > int(memory_entry.accepted_count or 0):
            confidence = 'منخفض'
        return service._normalize_account_tab_payload({
            'statement_tab': service.classification_service.infer_statement_from_main_tab(memory_entry.main_tab),
            'main_tab': memory_entry.main_tab,
            'sub_tab': memory_entry.sub_tab,
            'detail_tab': memory_entry.detail_tab,
            'classification_path_id': getattr(memory_entry, 'classification_path_id', None) or '',
            'suggestion_source': 'classification_memory',
            'suggestion_source_label': 'ذاكرة العميل السابقة' if memory_entry.client_id is not None else 'ذاكرة التبويب المتراكمة',
            'suggestion_confidence': confidence,
        })

    rule_based = service.classification_service.get_rule_based_tab_suggestion(account_name)
    if rule_based is not None:
        return rule_based

    if normalized_code and engagement_file.client_id is not None:
        current_version = service.version_repository.get_current_for_file(engagement_file.id)
        if current_version and current_version.account_tabs_json:
            try:
                tabs_snapshot = json.loads(current_version.account_tabs_json)
            except json.JSONDecodeError:
                tabs_snapshot = {}
            if isinstance(tabs_snapshot, dict):
                for payload in tabs_snapshot.values():
                    if not isinstance(payload, dict):
                        continue
                    previous_code = service.classification_service.normalize_account_code_lookup(str(payload.get('account_code') or ''))
                    if previous_code and previous_code == normalized_code:
                        normalized_payload = service._normalize_account_tab_payload(payload)
                        normalized_payload['suggestion_source'] = normalized_payload.get('suggestion_source') or 'same_client_code'
                        normalized_payload['suggestion_source_label'] = normalized_payload.get('suggestion_source_label') or 'مطابقة رقم حساب داخل نفس العميل'
                        normalized_payload['suggestion_confidence'] = normalized_payload.get('suggestion_confidence') or 'منخفض'
                        return normalized_payload
    return None
