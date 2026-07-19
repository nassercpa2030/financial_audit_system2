from __future__ import annotations

from copy import deepcopy
from datetime import UTC, datetime
import json
from typing import Any, TYPE_CHECKING

from .constants import (
    AdjustmentLineRef,
    BALANCE_LAYER_LABELS,
    LEGACY_SYSTEM_DIFFERENCE_DESCRIPTION,
    SYSTEM_DIFFERENCE_ACCOUNT_CODE,
    SYSTEM_DIFFERENCE_ACCOUNT_NAME,
)

if TYPE_CHECKING:
    from app.models.engagement_file import EngagementFile


class WorkingAdjustmentBaseMixin:
    def __init__(self, file_service) -> None:
        self.file_service = file_service

    def _now(self) -> datetime:
        return datetime.now(UTC).replace(tzinfo=None)

    def _layer_label(self, balance_layer: str | None) -> str:
        return BALANCE_LAYER_LABELS.get(str(balance_layer or "movement"), "حركات")

    def _load_payload(self, engagement_file: EngagementFile) -> dict[str, Any]:
        raw = str(getattr(engagement_file, "working_adjustments_json", "") or "").strip()
        if not raw:
            return {"entries": [], "counter": int(getattr(engagement_file, "working_adjustments_counter", 0) or 0)}
        try:
            payload = json.loads(raw)
        except Exception:
            payload = {"entries": [], "counter": 0}
        payload.setdefault("entries", [])
        payload.setdefault("counter", int(getattr(engagement_file, "working_adjustments_counter", 0) or payload.get("counter", 0) or 0))
        normalized_entries = []
        for entry in payload.get("entries", []):
            normalized_entries.append(self._normalize_entry(entry))
        payload["entries"] = normalized_entries
        return payload

    def _save_payload(self, engagement_file: EngagementFile, payload: dict[str, Any]) -> None:
        engagement_file.working_adjustments_json = json.dumps(payload, ensure_ascii=False)
        engagement_file.working_adjustments_counter = int(payload.get("counter", 0) or 0)
        engagement_file.working_adjustments_updated_at = self._now()
        if hasattr(self.file_service, "_invalidate_trial_balance_cache"):
            self.file_service._invalidate_trial_balance_cache(engagement_file)
        self.file_service.repository.save(engagement_file)

    def _normalize_entry(self, entry: dict[str, Any]) -> dict[str, Any]:
        entry = deepcopy(entry)
        entry.setdefault("balance_layer", "movement")
        entry.setdefault("balance_layer_label", self._layer_label(entry.get("balance_layer")))
        entry.setdefault("entry_scope", entry.get("balance_layer"))
        entry.setdefault("lines", [])
        for index, line in enumerate(entry.get("lines", []), start=1):
            line.setdefault("line_id", str(index))
            line.setdefault("account_code", "")
            line.setdefault("account_name", "")
            line.setdefault("description", "")
            line.setdefault("debit", 0.0)
            line.setdefault("credit", 0.0)
            line.setdefault("line_role", "entry")
        return entry

    def list_entries(self, engagement_file: EngagementFile) -> list[dict[str, Any]]:
        payload = self._load_payload(engagement_file)
        return list(payload.get("entries", []))

    def get_entry(self, engagement_file: EngagementFile, entry_id: str) -> dict[str, Any] | None:
        for entry in self.list_entries(engagement_file):
            if str(entry.get("entry_id")) == str(entry_id):
                return entry
        return None

    def _next_entry_id(self, payload: dict[str, Any]) -> tuple[str, int]:
        counter = int(payload.get("counter", 0) or 0) + 1
        payload["counter"] = counter
        return f"ADJ-{counter:04d}", counter

    def _build_account_options(self, standard_model: dict[str, Any] | None) -> list[dict[str, str]]:
        options: list[dict[str, str]] = []
        seen: set[tuple[str, str]] = set()
        for row in (standard_model or {}).get("rows", []) or []:
            code = str(row.get("account_code") or "").strip()
            name = str(row.get("account_name") or row.get("account_display") or "").strip()
            if not name:
                continue
            key = (code, name)
            if key in seen:
                continue
            seen.add(key)
            options.append({"account_code": code, "account_name": name, "label": f"{code} - {name}" if code else name})
        options.sort(key=lambda item: (item["account_code"], item["account_name"]))
        return options

    def _normalized_code(self, value: str | None) -> str:
        return "".join(ch for ch in str(value or "").strip() if ch.isalnum() or ch in {"-", "_"})

    def _is_legacy_system_difference_line(self, line: dict[str, Any]) -> bool:
        code = self._normalized_code(line.get("account_code"))
        name = str(line.get("account_name") or "").strip()
        role = str(line.get("line_role") or "")
        return code == self._normalized_code(SYSTEM_DIFFERENCE_ACCOUNT_CODE) or name == SYSTEM_DIFFERENCE_ACCOUNT_NAME or role == "difference"

    def _export_safe_line(self, line: dict[str, Any]) -> dict[str, Any]:
        safe_line = dict(line)
        if self._is_legacy_system_difference_line(safe_line):
            safe_line["account_code"] = ""
            safe_line["account_name"] = ""
            safe_line["description"] = LEGACY_SYSTEM_DIFFERENCE_DESCRIPTION
        return safe_line

    def _iter_export_lines(self, entry: dict[str, Any]) -> list[dict[str, Any]]:
        return [self._export_safe_line(line) for line in entry.get("lines", [])]

    def collect_approved_impacts(self, engagement_file: EngagementFile) -> list[AdjustmentLineRef]:
        refs: list[AdjustmentLineRef] = []
        for entry in self.list_entries(engagement_file):
            if str(entry.get("status")) != "approved":
                continue
            balance_layer = str(entry.get("balance_layer") or "movement")
            for line in self._iter_export_lines(entry):
                refs.append(
                    AdjustmentLineRef(
                        account_code=str(line.get("account_code") or "").strip(),
                        account_name=str(line.get("account_name") or "").strip(),
                        debit=float(line.get("debit") or 0.0),
                        credit=float(line.get("credit") or 0.0),
                        balance_layer=balance_layer,
                    )
                )
        return refs
