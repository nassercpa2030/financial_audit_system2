from __future__ import annotations


class CarryForwardEnrichmentMixin:
    def _apply_memory_suggestions(
        self,
        *,
        engagement_file,
        current_rows: list[dict[str, str]],
        best_tabs: dict[str, dict[str, str]],
        best_source_type: str | None,
        best_source_label: str | None,
    ) -> tuple[str | None, str | None]:
        existing_row_uids = set(best_tabs.keys())
        memory_matches = 0
        for row in current_rows:
            row_uid = str(row.get('row_uid') or '').strip()
            if not row_uid or row_uid in existing_row_uids:
                continue
            normalized_name = self.classification_service.normalize_account_lookup_name(
                str(row.get('account_name') or row.get('account_display') or '')
            )
            memory_entry = self.classification_memory_repository.get_best_match(
                normalized_name,
                client_id=engagement_file.client_id,
            )
            if memory_entry is None:
                continue
            confidence = 'متوسط'
            if memory_entry.accepted_count >= 3:
                confidence = 'عالٍ'
            elif memory_entry.accepted_count <= 1:
                confidence = 'منخفض'
            best_tabs[row_uid] = self._normalize_account_tab_payload({
                'main_tab': memory_entry.main_tab,
                'sub_tab': memory_entry.sub_tab,
                'detail_tab': getattr(memory_entry, 'detail_tab', None) or 'غير محدد',
                'classification_path_id': getattr(memory_entry, 'classification_path_id', None) or '',
                'suggestion_source': 'classification_memory',
                'suggestion_source_label': 'ذاكرة العميل السابقة' if memory_entry.client_id is not None else 'ذاكرة التبويب المتراكمة',
                'suggestion_confidence': confidence,
            })
            memory_matches += 1

        if memory_matches and not best_source_label:
            best_source_type = 'classification_memory'
            best_source_label = 'ذاكرة التبويب المتراكمة'
        return best_source_type, best_source_label

    def _apply_rule_based_suggestions(
        self,
        *,
        current_rows: list[dict[str, str]],
        best_tabs: dict[str, dict[str, str]],
        best_source_type: str | None,
        best_source_label: str | None,
    ) -> tuple[str | None, str | None]:
        rule_matches = 0
        for row in current_rows:
            row_uid = str(row.get('row_uid') or '').strip()
            if not row_uid or row_uid in best_tabs:
                continue
            suggestion = self.classification_service.get_rule_based_tab_suggestion(
                str(row.get('account_name') or row.get('account_display') or '')
            )
            if suggestion is None:
                continue
            best_tabs[row_uid] = suggestion
            rule_matches += 1

        if rule_matches and not best_source_label:
            best_source_type = 'rule_based'
            best_source_label = 'قواعد التبويب الابتدائية'
        return best_source_type, best_source_label

    def _persist_best_tabs(
        self,
        *,
        new_version,
        best_tabs: dict[str, dict[str, str]],
        best_source_type: str | None,
        best_source_label: str | None,
    ) -> None:
        if not best_tabs:
            return
        import json

        for payload in best_tabs.values():
            if not str(payload.get('suggestion_source_label') or '').strip():
                payload['suggestion_source_label'] = best_source_label
        new_version.account_tabs_json = json.dumps(best_tabs, ensure_ascii=False)
        new_version.auto_tab_matches_count = len(best_tabs)
        new_version.carry_forward_source_type = best_source_type
        new_version.carry_forward_source_label = best_source_label
        self.version_repository.save(new_version)
