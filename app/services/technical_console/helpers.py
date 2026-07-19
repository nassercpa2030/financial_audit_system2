from __future__ import annotations

from typing import Any

from app.core.public_codes import build_public_code
from app.models.system_registry import TechnicalChangeLog


class TechnicalConsoleHelpersMixin:
    def _log_entity_changes(self, *, entity_name: str, entity_id: int, entity_public_code: str | None, before: dict[str, Any], after: dict[str, Any], changed_by_label: str | None = None) -> None:
        changes = []
        for key, old_value in before.items():
            new_value = after.get(key)
            old_text = self._clean_optional(old_value) or ''
            new_text = self._clean_optional(new_value) or ''
            if old_text == new_text:
                continue
            changes.append(TechnicalChangeLog(
                entity_name=entity_name,
                entity_id=entity_id,
                entity_public_code=entity_public_code,
                action_key='update',
                field_name=key,
                old_value=old_text or None,
                new_value=new_text or None,
                changed_by_label=changed_by_label,
            ))
        for row in changes:
            self.session.add(row)
        self.session.flush()
        for row in changes:
            if not row.public_code:
                row.public_code = build_public_code('CHG', row.id)

    def _slug_code(self, *parts: str | None, prefix: str) -> str:
        clean_parts = [str(item).strip().replace(" ", "_") for item in parts if str(item or "").strip()]
        return f"{prefix}-" + "-".join(clean_parts[:4])

    def _clean_optional(self, value: Any) -> str | None:
        text = str(value or "").strip()
        return text or None
