from __future__ import annotations

from typing import Any

from .previous_file import CarryForwardPreviousFileMixin


class CarryForwardOpeningBalanceMixin(CarryForwardPreviousFileMixin):
    def get_opening_balance_comparison(self, engagement_file) -> dict[str, Any]:
        previous_file = self.find_previous_closed_file(engagement_file)
        if previous_file is None:
            return {
                "available": False,
                "reason": "لا يوجد ملف سابق مغلق لنفس العميل للمقارنة مع الأرصدة الافتتاحية.",
                "rows": [],
                "summary": {},
                "previous_file": None,
            }

        current_standard_model = self.get_trial_balance_standardized_model(engagement_file)
        previous_standard_model = self.get_trial_balance_standardized_model(previous_file)
        if not current_standard_model or not current_standard_model.get("available"):
            return {
                "available": False,
                "reason": "لا يمكن بناء مقارنة الافتتاحي قبل اكتمال النموذج المعياري الحالي.",
                "rows": [],
                "summary": {},
                "previous_file": previous_file,
            }
        if not previous_standard_model or not previous_standard_model.get("available"):
            return {
                "available": False,
                "reason": "تعذر قراءة النموذج المعياري المعتمد من الملف السابق المغلق.",
                "rows": [],
                "summary": {},
                "previous_file": previous_file,
            }

        def build_key(row: dict[str, Any]) -> str | None:
            account_code = self._normalize_account_code_lookup(str(row.get("account_code") or row.get("account_display") or ""))
            if account_code:
                return f"code:{account_code}"
            account_name = self._normalize_account_lookup_name(str(row.get("account_name") or row.get("account_display") or ""))
            if account_name:
                return f"name:{account_name}"
            return None

        def ensure_bucket(collection: dict[str, dict[str, Any]], key: str, row: dict[str, Any]) -> dict[str, Any]:
            bucket = collection.get(key)
            if bucket is None:
                bucket = {
                    "account_code": str(row.get("account_code") or "").strip(),
                    "account_name": str(row.get("account_name") or row.get("account_display") or "").strip(),
                    "previous_closing_debit_value": 0.0,
                    "previous_closing_credit_value": 0.0,
                    "current_opening_debit_value": 0.0,
                    "current_opening_credit_value": 0.0,
                }
                collection[key] = bucket
            else:
                if not bucket.get("account_code"):
                    bucket["account_code"] = str(row.get("account_code") or "").strip()
                if not bucket.get("account_name"):
                    bucket["account_name"] = str(row.get("account_name") or row.get("account_display") or "").strip()
            return bucket

        buckets: dict[str, dict[str, Any]] = {}
        for row in previous_standard_model.get("rows") or []:
            key = build_key(row)
            if not key:
                continue
            bucket = ensure_bucket(buckets, key, row)
            bucket["previous_closing_debit_value"] += float(row.get("closing_debit") or 0.0)
            bucket["previous_closing_credit_value"] += float(row.get("closing_credit") or 0.0)

        for row in current_standard_model.get("rows") or []:
            key = build_key(row)
            if not key:
                continue
            bucket = ensure_bucket(buckets, key, row)
            bucket["current_opening_debit_value"] += float(row.get("opening_debit") or 0.0)
            bucket["current_opening_credit_value"] += float(row.get("opening_credit") or 0.0)

        rows: list[dict[str, Any]] = []
        totals = {
            "previous_closing_debit": 0.0,
            "previous_closing_credit": 0.0,
            "current_opening_debit": 0.0,
            "current_opening_credit": 0.0,
            "difference_debit": 0.0,
            "difference_credit": 0.0,
        }
        matched_count = 0
        difference_count = 0
        for index, (_key, bucket) in enumerate(sorted(buckets.items(), key=lambda item: ((item[1].get("account_code") or ""), (item[1].get("account_name") or ""))), start=1):
            previous_debit = float(bucket["previous_closing_debit_value"] or 0.0)
            previous_credit = float(bucket["previous_closing_credit_value"] or 0.0)
            current_debit = float(bucket["current_opening_debit_value"] or 0.0)
            current_credit = float(bucket["current_opening_credit_value"] or 0.0)
            diff_debit = current_debit - previous_debit
            diff_credit = current_credit - previous_credit
            is_matched = abs(diff_debit) < 0.005 and abs(diff_credit) < 0.005
            if is_matched:
                matched_count += 1
            else:
                difference_count += 1
            totals["previous_closing_debit"] += previous_debit
            totals["previous_closing_credit"] += previous_credit
            totals["current_opening_debit"] += current_debit
            totals["current_opening_credit"] += current_credit
            totals["difference_debit"] += diff_debit
            totals["difference_credit"] += diff_credit
            rows.append({
                "sequence": index,
                "account_code": bucket.get("account_code") or "—",
                "account_name": bucket.get("account_name") or "—",
                "previous_closing_debit": round(previous_debit),
                "previous_closing_credit": round(previous_credit),
                "current_opening_debit": round(current_debit),
                "current_opening_credit": round(current_credit),
                "difference_debit": round(diff_debit),
                "difference_credit": round(diff_credit),
                "status_label": "مطابق" if is_matched else "يوجد فرق",
                "status_key": "matched" if is_matched else "difference",
                "has_difference": not is_matched,
            })

        return {
            "available": True,
            "reason": "",
            "previous_file": previous_file,
            "rows": rows,
            "summary": {
                "matched_count": matched_count,
                "difference_count": difference_count,
                "row_count": len(rows),
                "previous_closing_debit": round(totals["previous_closing_debit"]),
                "previous_closing_credit": round(totals["previous_closing_credit"]),
                "current_opening_debit": round(totals["current_opening_debit"]),
                "current_opening_credit": round(totals["current_opening_credit"]),
                "difference_debit": round(totals["difference_debit"]),
                "difference_credit": round(totals["difference_credit"]),
                "is_balanced": abs(totals["difference_debit"]) < 0.005 and abs(totals["difference_credit"]) < 0.005,
            },
        }
