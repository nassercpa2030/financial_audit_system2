from __future__ import annotations

from app.core.runtime_safety import managed_write
from app.models.engagement_file import EngagementFile


class ClassificationLearningMixin:
    def _learn_from_tab_updates(
        self,
        engagement_file: EngagementFile,
        changed_row_uids: set[str],
        previous_tabs_with_meta: dict[str, dict[str, str]],
    ) -> None:
        if not changed_row_uids:
            return
        standard_model = self.get_trial_balance_standardized_model(engagement_file)
        if not standard_model or not standard_model.get('available'):
            return

        rows_by_uid = {str(row.get('row_uid') or ''): row for row in standard_model.get('rows', [])}
        client_id = engagement_file.client_id
        changed = False
        for row_uid in changed_row_uids:
            row = rows_by_uid.get(row_uid)
            if not row:
                continue
            main_tab = str(row.get('main_tab') or '').strip() or 'غير مبوب'
            sub_tab = str(row.get('sub_tab') or '').strip() or 'غير محدد'
            detail_tab = str(row.get('detail_tab') or '').strip() or 'غير محدد'
            if str(row.get('statement_tab') or '').strip() in {'', 'غير مبوب'} or main_tab == 'غير مبوب' or sub_tab == 'غير محدد' or detail_tab in {'', 'غير محدد'}:
                continue
            account_name = str(row.get('account_name') or row.get('account_display') or '').strip()
            normalized_name = self._normalize_account_lookup_name(account_name)
            if not normalized_name:
                continue
            previous_meta = previous_tabs_with_meta.get(row_uid, {})
            suggested_main = str(previous_meta.get('main_tab') or '').strip()
            suggested_sub = str(previous_meta.get('sub_tab') or '').strip()
            suggested_detail = str(previous_meta.get('detail_tab') or '').strip()
            suggestion_source = str(previous_meta.get('suggestion_source') or '').strip()
            classification_path_id = previous_meta.get('classification_path_id')
            entry = self.classification_memory_repository.get_or_create(
                normalized_account_name=normalized_name,
                main_tab=main_tab,
                sub_tab=sub_tab,
                detail_tab=detail_tab,
                client_id=client_id,
                account_name_sample=account_name,
                statement_name=str(row.get('statement_tab') or '').strip() or None,
                classification_path_id=int(classification_path_id) if str(classification_path_id or '').isdigit() else None,
            )
            entry.usage_count += 1
            if suggestion_source:
                if suggested_main == main_tab and suggested_sub == sub_tab and suggested_detail == detail_tab:
                    entry.accepted_count += 1
                else:
                    entry.corrected_count += 1
            else:
                entry.accepted_count += 1
            self.repository.session.add(entry)
            changed = True

            global_entry = self.classification_memory_repository.get_or_create(
                normalized_account_name=normalized_name,
                main_tab=main_tab,
                sub_tab=sub_tab,
                detail_tab=detail_tab,
                client_id=None,
                account_name_sample=account_name,
                statement_name=str(row.get('statement_tab') or '').strip() or None,
            )
            global_entry.usage_count += 1
            if suggestion_source:
                if suggested_main == main_tab and suggested_sub == sub_tab and suggested_detail == detail_tab:
                    global_entry.accepted_count += 1
                else:
                    global_entry.corrected_count += 1
            else:
                global_entry.accepted_count += 1
            self.repository.session.add(global_entry)
            changed = True

        if changed:
            with managed_write(self.repository.session, operation='classification_learning.update_memory'):
                self.repository.session.flush()
