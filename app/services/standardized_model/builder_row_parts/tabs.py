from __future__ import annotations

from typing import Any

from app.models.engagement_file import EngagementFile


class StandardizedModelRowTabsMixin:
    def _apply_standardized_tabs(self, *, item: dict[str, Any], engagement_file: EngagementFile, account_tabs: dict[str, dict[str, str]]) -> None:
        saved_tab_info = self._normalize_account_tab_payload(account_tabs.get(item["row_uid"]) or {})
        if not saved_tab_info or str(saved_tab_info.get("main_tab") or "").strip() in {"", "غير مبوب"}:
            inferred_tab_info = self.classification_service.infer_runtime_account_tab_suggestion(
                engagement_file=engagement_file,
                account_name=str(item.get("account_name") or item.get("account_display") or ""),
                account_code=str(item.get("account_code") or ""),
            )
            if inferred_tab_info is not None:
                saved_tab_info = inferred_tab_info
        statement_tab = str(saved_tab_info.get("statement_tab") or "غير مبوب").strip() or "غير مبوب"
        main_tab = str(saved_tab_info.get("main_tab") or "غير مبوب").strip() or "غير مبوب"
        sub_tab = str(saved_tab_info.get("sub_tab") or "غير محدد").strip() or "غير محدد"
        detail_tab = str(saved_tab_info.get("detail_tab") or "غير محدد").strip() or "غير محدد"

        item["closing_side"] = "مدين" if item["closing_balance"] > 0 else "دائن" if item["closing_balance"] < 0 else "متعادل"
        item["closing_balance_abs"] = abs(item["closing_balance"])
        item["normalized_account_code"] = self._normalize_account_code_value(item["account_code"])
        item["statement_tab"] = statement_tab
        item["main_tab"] = main_tab
        item["sub_tab"] = sub_tab
        item["detail_tab"] = detail_tab
        item["account_tab"] = main_tab
        item["suggestion_source"] = str(saved_tab_info.get("suggestion_source") or "").strip()
        item["suggestion_source_label"] = str(saved_tab_info.get("suggestion_source_label") or "").strip()
        item["suggestion_confidence"] = str(saved_tab_info.get("suggestion_confidence") or "").strip()
        item["classification_origin"] = str(saved_tab_info.get("classification_origin") or "").strip()
        item["classification_origin_label"] = str(saved_tab_info.get("classification_origin_label") or "").strip()
        if not item["suggestion_source_label"]:
            fallback_source_labels = {
                "manual": "تعديل يدوي",
                "system": "من قاعدة النظام",
                "imported_new": "مستحدث من الملف",
                "imported_excel": "مستورد من الميزان المرفوع",
                "excel_roundtrip": "تحديث مستورد من Excel",
                "runtime_rule": "قواعد تبويب ابتدائية",
                "memory": "من الذاكرة",
            }
            item["suggestion_source_label"] = fallback_source_labels.get(item["suggestion_source"] or item["classification_origin"], item["classification_origin_label"] or "—")
        if not item["suggestion_confidence"]:
            fallback_confidence = {
                "manual": "مؤكد",
                "system": "مؤكد",
                "imported_new": "متوسط",
                "imported_excel": "متوسط",
                "excel_roundtrip": "متوسط",
                "runtime_rule": "متوسط",
                "memory": "عالٍ",
            }
            item["suggestion_confidence"] = fallback_confidence.get(item["suggestion_source"] or item["classification_origin"], "—")
        item["classification_filter_source"] = self._normalize_classification_filter_source(item["classification_origin"])
        filled_levels = sum(1 for value in [statement_tab, main_tab, sub_tab, detail_tab] if str(value).strip() not in {'', 'غير مبوب', 'غير محدد'})
        if filled_levels == 0:
            item["classification_status"] = 'none'
            item["classification_status_label"] = 'غير مبوب'
        elif filled_levels < 4:
            item["classification_status"] = 'partial'
            item["classification_status_label"] = 'مبوب جزئيًا'
        else:
            item["classification_status"] = 'full'
            item["classification_status_label"] = 'مبوب كاملًا'
        item["tab_source_display"] = item["classification_origin_label"] or ('تعديل يدوي' if item["classification_status"] == 'full' else '')
        item["external_id"] = f"TBMAP-{engagement_file.id}-{item['row_uid']}"
