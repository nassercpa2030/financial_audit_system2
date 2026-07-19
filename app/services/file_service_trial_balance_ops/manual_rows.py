from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any

from app.models.engagement_file import EngagementFile


class TrialBalanceManualRowsMixin:
    def _load_manual_rows(self, raw_manual_rows_json: str | None) -> list[dict[str, Any]]:
        if not raw_manual_rows_json:
            return []
        try:
            payload = json.loads(raw_manual_rows_json)
        except json.JSONDecodeError:
            return []
        if not isinstance(payload, list):
            return []
        normalized_rows: list[dict[str, Any]] = []
        for index, item in enumerate(payload, start=1):
            if not isinstance(item, dict):
                continue
            row_uid = str(item.get("row_uid") or "").strip() or f"m{index}"
            normalized_rows.append(
                {
                    "row_uid": row_uid,
                    "source_row_number": item.get("source_row_number") or f"يدوي {index}",
                    "after_row_uid": str(item.get("after_row_uid") or "").strip() or None,
                    "is_manual": True,
                    "account_display": str(item.get("account_display") or "").strip(),
                    "account_code": str(item.get("account_code") or "").strip(),
                    "account_name": str(item.get("account_name") or "").strip(),
                    "opening_debit": self._parse_numeric_value(item.get("opening_debit")),
                    "opening_credit": self._parse_numeric_value(item.get("opening_credit")),
                    "period_debit": self._parse_numeric_value(item.get("period_debit")),
                    "period_credit": self._parse_numeric_value(item.get("period_credit")),
                    "closing_debit": self._parse_numeric_value(item.get("closing_debit")),
                    "closing_credit": self._parse_numeric_value(item.get("closing_credit")),
                    "closing_balance": self._parse_numeric_value(item.get("closing_balance")),
                }
            )
        return normalized_rows

    def add_trial_balance_manual_row(
        self,
        *,
        engagement_file: EngagementFile,
        after_row_uid: str | None,
    ) -> EngagementFile:
        manual_rows = self._load_manual_rows(engagement_file.trial_balance_manual_rows_json)
        manual_rows.append(
            {
                "row_uid": f"m{int(datetime.now(timezone.utc).timestamp() * 1000)}",
                "source_row_number": "يدوي",
                "after_row_uid": str(after_row_uid or "").strip() or None,
                "account_display": "",
                "account_code": "",
                "account_name": "",
                "opening_debit": 0,
                "opening_credit": 0,
                "period_debit": 0,
                "period_credit": 0,
                "closing_debit": 0,
                "closing_credit": 0,
                "closing_balance": 0,
            }
        )
        engagement_file.trial_balance_manual_rows_json = json.dumps(manual_rows, ensure_ascii=False)
        self._update_current_version_from_file(engagement_file)
        self._invalidate_trial_balance_cache(engagement_file)
        return self.repository.save(engagement_file)

    def save_trial_balance_manual_row(
        self,
        *,
        engagement_file: EngagementFile,
        row_uid: str,
        payload: dict[str, Any],
    ) -> EngagementFile:
        manual_rows = self._load_manual_rows(engagement_file.trial_balance_manual_rows_json)
        clean_row_uid = str(row_uid or "").strip()
        if not clean_row_uid:
            raise ValueError("معرّف الصف اليدوي غير صالح.")
        updated = False
        for item in manual_rows:
            if item.get("row_uid") != clean_row_uid:
                continue
            item["account_display"] = str(payload.get("account_display") or "").strip()
            item["account_code"] = str(payload.get("account_code") or "").strip()
            item["account_name"] = str(payload.get("account_name") or "").strip()
            for field in [
                "opening_debit",
                "opening_credit",
                "period_debit",
                "period_credit",
                "closing_debit",
                "closing_credit",
                "closing_balance",
            ]:
                item[field] = self._parse_numeric_value(payload.get(field))
            updated = True
            break
        if not updated:
            raise ValueError("لم يتم العثور على الصف اليدوي المطلوب.")
        engagement_file.trial_balance_manual_rows_json = json.dumps(manual_rows, ensure_ascii=False) if manual_rows else None
        self._update_current_version_from_file(engagement_file)
        self._invalidate_trial_balance_cache(engagement_file)
        saved = self.repository.save(engagement_file)
        self.materialize_standardized_trial_balance(saved)
        return saved

    def delete_trial_balance_manual_row(
        self,
        *,
        engagement_file: EngagementFile,
        row_uid: str,
    ) -> EngagementFile:
        clean_row_uid = str(row_uid or "").strip()
        manual_rows = [
            item
            for item in self._load_manual_rows(engagement_file.trial_balance_manual_rows_json)
            if str(item.get("row_uid") or "").strip() != clean_row_uid
        ]
        engagement_file.trial_balance_manual_rows_json = json.dumps(manual_rows, ensure_ascii=False) if manual_rows else None
        self._update_current_version_from_file(engagement_file)
        self._invalidate_trial_balance_cache(engagement_file)
        saved = self.repository.save(engagement_file)
        self.materialize_standardized_trial_balance(saved)
        return saved
