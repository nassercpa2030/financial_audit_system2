from __future__ import annotations

from typing import Any

from sqlalchemy import select

from app.core.public_codes import build_public_code
from app.core.runtime_safety import managed_write, persist_entity
from app.models.classification_schema import ClassificationPath


def get_classification_path_for_edit(service, path_id: int | None) -> ClassificationPath | None:
    if not path_id:
        return None
    return service.session.get(ClassificationPath, path_id)


def update_classification_path_overrides(service, path_id: int, payload: dict[str, Any], *, changed_by_label: str | None = None) -> ClassificationPath:
    item = service.session.get(ClassificationPath, path_id)
    if item is None:
        raise ValueError("Classification path not found")
    before = {
        "display_main_tab_ar": item.display_main_tab_ar,
        "display_sub_tab_ar": item.display_sub_tab_ar,
        "display_detail_tab_ar": item.display_detail_tab_ar,
        "display_main_tab_en": item.display_main_tab_en,
        "display_sub_tab_en": item.display_sub_tab_en,
        "display_detail_tab_en": item.display_detail_tab_en,
        "standard_code_override": item.standard_code_override,
        "sort_order": str(item.sort_order),
        "is_active": "1" if item.is_active else "0",
    }
    item.display_main_tab_ar = service._clean_optional(payload.get("display_main_tab_ar"))
    item.display_sub_tab_ar = service._clean_optional(payload.get("display_sub_tab_ar"))
    item.display_detail_tab_ar = service._clean_optional(payload.get("display_detail_tab_ar"))
    item.display_main_tab_en = service._clean_optional(payload.get("display_main_tab_en"))
    item.display_sub_tab_en = service._clean_optional(payload.get("display_sub_tab_en"))
    item.display_detail_tab_en = service._clean_optional(payload.get("display_detail_tab_en"))
    item.standard_code_override = service._clean_optional(payload.get("standard_code_override"))
    sort_order_value = str(payload.get("sort_order") or item.sort_order).strip()
    item.sort_order = int(sort_order_value) if sort_order_value else item.sort_order
    item.is_active = str(payload.get("is_active") or "0") in {"1", "true", "True", "on"}
    service.session.flush()
    after = {
        "display_main_tab_ar": item.display_main_tab_ar,
        "display_sub_tab_ar": item.display_sub_tab_ar,
        "display_detail_tab_ar": item.display_detail_tab_ar,
        "display_main_tab_en": item.display_main_tab_en,
        "display_sub_tab_en": item.display_sub_tab_en,
        "display_detail_tab_en": item.display_detail_tab_en,
        "standard_code_override": item.standard_code_override,
        "sort_order": str(item.sort_order),
        "is_active": "1" if item.is_active else "0",
    }
    service._log_entity_changes(
        entity_name="classification_paths",
        entity_id=item.id,
        entity_public_code=item.public_code or build_public_code("DEF", item.id),
        before=before,
        after=after,
        changed_by_label=changed_by_label,
    )
    with managed_write(service.session, operation='technical_console.update_classification_path_overrides'):
        return persist_entity(service.session, item)


def list_classification_paths(service) -> list[dict[str, Any]]:
    rows = service.session.scalars(select(ClassificationPath).order_by(ClassificationPath.statement_name.asc(), ClassificationPath.sort_order.asc(), ClassificationPath.id.asc())).all()
    return [{
        "id": item.id,
        "public_code": item.public_code or build_public_code("DEF", item.id),
        "statement_name": item.statement_name,
        "main_tab": item.main_tab,
        "sub_tab": item.sub_tab,
        "detail_tab": item.detail_tab,
        "effective_main_tab_ar": item.display_main_tab_ar or item.main_tab,
        "effective_sub_tab_ar": item.display_sub_tab_ar or item.sub_tab,
        "effective_detail_tab_ar": item.display_detail_tab_ar or item.detail_tab,
        "display_main_tab_en": item.display_main_tab_en or "—",
        "display_sub_tab_en": item.display_sub_tab_en or "—",
        "display_detail_tab_en": item.display_detail_tab_en or "—",
        "standard_code": item.standard_code_override or service.resolve_standard_code(item.statement_name, item.main_tab, item.sub_tab, item.detail_tab),
        "sort_order": item.sort_order,
        "is_active": bool(item.is_active),
        "has_override": bool(item.display_main_tab_ar or item.display_sub_tab_ar or item.display_detail_tab_ar or item.display_main_tab_en or item.display_sub_tab_en or item.display_detail_tab_en or item.standard_code_override),
    } for item in rows]
