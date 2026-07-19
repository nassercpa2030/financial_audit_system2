"""Mapping preview row builder extracted from MappingService."""
from typing import Any


class MappingPreviewMixin:
    """Methods for building mapping preview rows and field metadata."""

    def build_mapping_preview_rows(
        self,
        *,
        rows: list[list[str]],
        mapping: dict[str, str],
        headers: list[str],
    ) -> list[dict[str, str]]:
        preview_rows: list[dict[str, str]] = []
        for row in rows[:8]:
            item: dict[str, str] = {}
            for field_key, _field_label in self.COLUMN_MAPPING_FIELDS:
                index_value = mapping.get(field_key)
                if index_value is None or not index_value.isdigit():
                    item[field_key] = ''
                    continue
                column_index = int(index_value)
                item[field_key] = row[column_index] if column_index < len(row) else ''
            account_display = item.get('account_display', '')
            code = item.get('account_code', '')
            name = item.get('account_name', '')
            if account_display and not code and not name:
                parts = ' '.join(account_display.split()).split(' ', 1)
                if parts and parts[0].replace('/', '').replace('-', '').isdigit():
                    code = parts[0]
                    name = parts[1].strip() if len(parts) > 1 else ''
            elif account_display and not code and account_display.replace('/', '').replace('-', '').isdigit() and name:
                code = account_display
            if not account_display:
                account_display = ' - '.join(part for part in [code, name] if part)
            elif code == account_display and name:
                account_display = ' - '.join(part for part in [code, name] if part)
            elif code == account_display:
                code = ''
            elif name == account_display:
                name = ''
            item['account_code'] = code
            item['account_name'] = name
            item['account_compound'] = account_display
            preview_rows.append(item)
        return preview_rows

    def get_mapping_fields(self) -> list[dict[str, Any]]:
        return [
            {
                'group_key': 'accounting' if key in self.REQUIRED_ACCOUNTING_FIELDS else 'classification',
                'key': key,
                'label': label,
            }
            for key, label in self.COLUMN_MAPPING_FIELDS
        ]
