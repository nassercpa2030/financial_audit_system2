from __future__ import annotations

import json
from typing import Any

from app.models.engagement_file import EngagementFile


class FileServiceCorePartnersMixin:
    def _normalize_partner_entries(self, entries: list[dict[str, Any]] | None) -> list[dict[str, Any]]:
        normalized: list[dict[str, Any]] = []
        for entry in entries or []:
            raw_name = str((entry or {}).get("name", "")).strip()
            raw_ratio = (entry or {}).get("ratio", "")
            if not raw_name and str(raw_ratio).strip() == "":
                continue
            try:
                ratio_value = float(str(raw_ratio).replace('%', '').strip() or 0)
            except Exception:
                ratio_value = 0.0
            normalized.append({
                "name": raw_name,
                "ratio": ratio_value,
                "ratio_display": f"{ratio_value:g}",
            })
        return normalized

    def get_partner_entries(self, engagement_file: EngagementFile) -> list[dict[str, Any]]:
        raw = getattr(engagement_file, "partner_entries_json", None)
        if not raw:
            return []
        try:
            parsed = json.loads(raw)
        except Exception:
            return []
        if not isinstance(parsed, list):
            return []
        return self._normalize_partner_entries(parsed)

    def set_partner_entries(self, engagement_file: EngagementFile, entries: list[dict[str, Any]]) -> EngagementFile:
        normalized = self._normalize_partner_entries(entries)
        engagement_file.partner_entries_json = json.dumps([
            {"name": item["name"], "ratio": item["ratio"]} for item in normalized
        ], ensure_ascii=False) if normalized else None
        return self.repository.save(engagement_file)
