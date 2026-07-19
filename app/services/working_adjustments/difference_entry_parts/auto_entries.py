from __future__ import annotations

from typing import Any

from app.models.engagement_file import EngagementFile


def ensure_difference_entries(self, engagement_file: EngagementFile, standard_model: dict[str, Any] | None) -> list[dict[str, Any]]:
    if not standard_model or not standard_model.get("available"):
        return []
    payload = self._load_payload(engagement_file)
    created_or_existing: list[dict[str, Any]] = []
    created_any = False
    for phase_key, phase_label in (("opening", "الرصيد الافتتاحي"), ("period", "حركات الفترة")):
        phase = ((standard_model.get("phase_balances") or {}).get(phase_key) or {})
        diff_value = float(phase.get("difference_value") or phase.get("difference") or 0.0)
        direction = str(phase.get("status") or "balanced")
        if diff_value <= 0.000001 or direction == "balanced":
            continue
        existing = self._find_active_difference_entry(
            payload,
            phase_key=phase_key,
            difference_value=diff_value,
            direction=direction,
        )
        if existing is not None:
            created_or_existing.append(existing)
            continue
        entry_id, sequence = self._next_entry_id(payload)
        balance_layer = "opening" if phase_key == "opening" else "movement"
        entry = {
            "entry_id": entry_id,
            "sequence": sequence,
            "entry_type": "difference_settlement",
            "title": f"قيد تسوية فروقات {phase_label}",
            "status": "draft",
            "entry_date": self._now().date().isoformat(),
            "source": "system_auto",
            "source_label": "اقتراح تلقائي من النظام",
            "balance_layer": balance_layer,
            "balance_layer_label": self._layer_label(balance_layer),
            "description": f"قيد تسوية فروقات {phase_label} المقترح بعد قراءة ميزان المراجعة.",
            "difference_summary": {
                "phase_key": phase_key,
                "phase_label": phase_label,
                "difference_value": diff_value,
                "difference": f"{diff_value:g}",
                "direction": direction,
                "direction_label": phase.get("larger_side_label") or phase.get("direction_label") or "",
                "larger_side_label": phase.get("larger_side_label") or "",
                "left_value": phase.get("debit_total") or standard_model.get("totals", {}).get(f"{phase_key}_debit", "0"),
                "right_value": phase.get("credit_total") or standard_model.get("totals", {}).get(f"{phase_key}_credit", "0"),
            },
            "lines": self._build_difference_lines(
                standard_model=standard_model,
                phase_key=phase_key,
                diff_value=diff_value,
                direction=direction,
            ),
            "pdf_relative_path": None,
            "xlsx_relative_path": None,
            "created_at": self._now().isoformat(),
            "updated_at": self._now().isoformat(),
        }
        payload.setdefault("entries", []).append(entry)
        created_or_existing.append(entry)
        created_any = True
    if created_any:
        self._save_payload(engagement_file, payload)
    return created_or_existing


def ensure_difference_entry(self, engagement_file: EngagementFile, standard_model: dict[str, Any] | None) -> dict[str, Any] | None:
    entries = self.ensure_difference_entries(engagement_file, standard_model)
    return entries[0] if entries else None
