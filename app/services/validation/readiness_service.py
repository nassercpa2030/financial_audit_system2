from __future__ import annotations

from collections import Counter
from typing import Any


class ReadinessService:
    @staticmethod
    def _normalize_source(value: str | None) -> str:
        clean = str(value or "").strip().lower()
        if clean in {"imported", "imported_new", "imported_excel", "excel_roundtrip"}:
            return "imported"
        if clean in {"manual", "manual_include", "manual_exclude"}:
            return "manual"
        if clean in {"system", "system_memory", "classification_memory", "rule_based", "suggested_system"}:
            return "system"
        return clean

    def build_standardized_model_readiness(self, rows: list[dict[str, Any]], balance_validation: dict[str, Any] | None = None) -> dict[str, Any]:
        total_rows = len(rows)
        status_counter = Counter(str(row.get("classification_status") or "none") for row in rows)
        source_counter = Counter(self._normalize_source(row.get("classification_origin")) for row in rows)

        blockers: list[dict[str, str]] = []
        warnings: list[dict[str, str]] = []

        unclassified_count = int(status_counter.get("none", 0))
        partial_count = int(status_counter.get("partial", 0))
        full_count = int(status_counter.get("full", 0))

        if unclassified_count:
            blockers.append({
                "code": "unclassified_rows",
                "label": f"يوجد {unclassified_count} صف غير مبوب بالكامل.",
            })
        if partial_count:
            blockers.append({
                "code": "partial_rows",
                "label": f"يوجد {partial_count} صف مبوب جزئيًا ويحتاج استكمال المستويات الأربعة.",
            })
        validation_summary = balance_validation or {}
        invalid_row_count = int(validation_summary.get("invalid_count", 0) or 0)
        totals_summary = validation_summary.get("totals") if isinstance(validation_summary.get("totals"), dict) else {}
        if invalid_row_count:
            blockers.append({
                "code": "trial_balance_row_diff",
                "label": f"يوجد {invalid_row_count} صف لا يحقق معادلة صافي الافتتاحي + صافي الحركات = صافي الختامي.",
            })
        if totals_summary and float(totals_summary.get("difference_value") or 0.0) > 0:
            blockers.append({
                "code": "trial_balance_total_diff",
                "label": f"يوجد فرق إجمالي في اتزان الميزان بقيمة {totals_summary.get('difference') or 0} ويجب معالجته قبل المتابعة.",
            })
        imported_count = int(source_counter.get("imported", 0))
        manual_count = int(source_counter.get("manual", 0))
        system_count = int(source_counter.get("system", 0))

        if imported_count and not blockers:
            warnings.append({
                "code": "imported_rows_review",
                "label": f"يوجد {imported_count} صف مصدره ملف مستورد؛ يُفضّل إجراء مراجعة عينات قبل الاعتماد النهائي.",
            })
        if manual_count:
            warnings.append({
                "code": "manual_rows_review",
                "label": f"يوجد {manual_count} صف تم تبويبه يدويًا؛ يُفضّل التأكد من اتساقه مع سياسة التبويب.",
            })

        if blockers:
            readiness_status = "not_ready"
            readiness_label = "غير جاهز"
        elif warnings:
            readiness_status = "ready_with_notes"
            readiness_label = "جاهز مع ملاحظات"
        else:
            readiness_status = "ready"
            readiness_label = "جاهز"

        return {
            "status": readiness_status,
            "label": readiness_label,
            "summary": {
                "total_rows": total_rows,
                "unclassified_count": unclassified_count,
                "partial_count": partial_count,
                "full_count": full_count,
                "system_count": system_count,
                "imported_count": imported_count,
                "manual_count": manual_count,
            },
            "blockers": blockers,
            "warnings": warnings,
            "balance_validation": balance_validation or {},
        }
