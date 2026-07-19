from __future__ import annotations

import json


def _normalize_imported_tab_label(self, value: str | None) -> str:
    raw = str(value or "").strip()
    if not raw:
        return ""
    compact = " ".join(raw.replace("_", " ").replace("-", " ").split())
    replacements = {
        "تبويب مستوى أول": "تبويب مستوى اول",
        "المستوي": "المستوى",
    }
    for source, target in replacements.items():
        compact = compact.replace(source, target)
    return compact


def _load_mapping(self, raw_mapping_json: str | None) -> dict[str, str]:
    if not raw_mapping_json:
        return {}
    try:
        payload = json.loads(raw_mapping_json)
    except json.JSONDecodeError:
        return {}
    if not isinstance(payload, dict):
        return {}
    return {str(key): str(value) for key, value in payload.items()}


def _normalize_account_tab_payload(self, payload: dict[str, str] | str | None) -> dict[str, str]:
    if isinstance(payload, dict):
        legacy_main_tab = str(payload.get("main_tab") or payload.get("account_tab") or "").strip() or "غير مبوب"
        legacy_sub_tab = str(payload.get("sub_tab") or "").strip() or "غير محدد"
        statement_tab = str(payload.get("statement_tab") or "").strip()
        main_tab = legacy_main_tab
        sub_tab = legacy_sub_tab
        detail_tab = str(payload.get("detail_tab") or "").strip() or "غير محدد"
        suggestion_source = str(payload.get("suggestion_source") or "").strip()
        suggestion_source_label = str(payload.get("suggestion_source_label") or "").strip()
        suggestion_confidence = str(payload.get("suggestion_confidence") or "").strip()
        classification_path_id = str(payload.get("classification_path_id") or "").strip()
        classification_origin = str(payload.get("classification_origin") or "").strip()
        classification_origin_label = str(payload.get("classification_origin_label") or "").strip()
    else:
        statement_tab = ""
        main_tab = str(payload or "").strip() or "غير مبوب"
        sub_tab = "غير محدد"
        detail_tab = "غير محدد"
        suggestion_source = ""
        suggestion_source_label = ""
        suggestion_confidence = ""
        classification_path_id = ""
        classification_origin = ""
        classification_origin_label = ""

    if main_tab == "تكلفة المبيعات":
        statement_tab = statement_tab or "قائمة الدخل"
        main_tab = "المصروفات"
        if sub_tab == "غير محدد":
            sub_tab = "تكلفة المبيعات"

    if not statement_tab:
        statement_tab = self._infer_statement_from_main_tab(main_tab)

    allowed_main_by_statement = self.get_account_main_tab_map()
    if statement_tab not in allowed_main_by_statement:
        statement_tab = "غير مبوب"
    if main_tab not in allowed_main_by_statement.get(statement_tab, ["غير مبوب"]):
        if main_tab in {"الأصول", "الخصوم", "حقوق الملكية", "الإيرادات", "المصروفات", "حسابات خارجية"}:
            statement_tab = self._infer_statement_from_main_tab(main_tab)
        else:
            main_tab = "غير مبوب"
            statement_tab = "غير مبوب"

    allowed_sub_tabs = self.get_account_sub_tab_map().get(main_tab, ["غير محدد"])
    if sub_tab not in allowed_sub_tabs:
        sub_tab = allowed_sub_tabs[0] if allowed_sub_tabs else "غير محدد"

    allowed_detail_tabs = self.get_account_detail_tab_map().get(
        self._build_detail_key(main_tab, sub_tab),
        ["غير محدد"],
    )
    if detail_tab not in allowed_detail_tabs:
        detail_tab = allowed_detail_tabs[0] if allowed_detail_tabs else "غير محدد"

    return {
        "statement_tab": statement_tab,
        "main_tab": main_tab,
        "sub_tab": sub_tab,
        "detail_tab": detail_tab,
        "suggestion_source": suggestion_source,
        "suggestion_source_label": suggestion_source_label,
        "suggestion_confidence": suggestion_confidence,
        "classification_path_id": classification_path_id,
        "classification_origin": classification_origin,
        "classification_origin_label": classification_origin_label,
    }


def _load_account_tabs_with_metadata(self, raw_tabs_json: str | None) -> dict[str, dict[str, str]]:
    if not raw_tabs_json:
        return {}
    try:
        payload = json.loads(raw_tabs_json)
    except json.JSONDecodeError:
        return {}
    if not isinstance(payload, dict):
        return {}
    normalized: dict[str, dict[str, str]] = {}
    for key, value in payload.items():
        row_uid = str(key or "").strip()
        if not row_uid:
            continue
        normalized[row_uid] = self._normalize_account_tab_payload(value)
    return normalized


def _load_account_tabs(self, raw_tabs_json: str | None) -> dict[str, dict[str, str]]:
    loaded = self._load_account_tabs_with_metadata(raw_tabs_json)
    return {
        row_uid: {
            "statement_tab": payload.get("statement_tab", "غير مبوب"),
            "main_tab": payload.get("main_tab", "غير مبوب"),
            "sub_tab": payload.get("sub_tab", "غير محدد"),
            "detail_tab": payload.get("detail_tab", "غير محدد"),
            "classification_path_id": payload.get("classification_path_id", ""),
        }
        for row_uid, payload in loaded.items()
    }
