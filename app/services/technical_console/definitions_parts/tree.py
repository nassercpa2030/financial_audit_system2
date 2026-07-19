from __future__ import annotations

from sqlalchemy import select

from app.models.classification_schema import ClassificationPath


def list_definition_lines(service) -> list[dict[str, object]]:
    rows = service.session.scalars(select(ClassificationPath).where(ClassificationPath.is_active.is_(True)).order_by(ClassificationPath.statement_name.asc(), ClassificationPath.sort_order.asc(), ClassificationPath.id.asc())).all()
    tree: list[dict[str, object]] = []
    seen_statements: set[str] = set()
    seen_main: set[tuple[str, str]] = set()
    seen_sub: set[tuple[str, str, str]] = set()
    for item in rows:
        statement_name = item.statement_name
        standard_code = item.standard_code_override or service.resolve_standard_code(statement_name, item.main_tab, item.sub_tab, item.detail_tab)
        effective_main = item.display_main_tab_ar or item.main_tab
        effective_sub = item.display_sub_tab_ar or item.sub_tab
        effective_detail = item.display_detail_tab_ar or item.detail_tab
        if statement_name not in seen_statements:
            tree.append({"row_type": "statement", "statement_name": statement_name, "code": service._slug_code(statement_name, prefix="STM"), "title_ar": statement_name, "title_en": "—", "original_title_ar": statement_name, "parent_title": None, "standard_code": service.resolve_standard_code(statement_name, None, None, None), "sort_order": item.sort_order, "is_system": True, "has_override": False})
            seen_statements.add(statement_name)
        main_key = (statement_name, effective_main)
        if main_key not in seen_main:
            tree.append({"row_type": "main", "statement_name": statement_name, "code": service._slug_code(statement_name, effective_main, prefix="MNU"), "title_ar": effective_main, "title_en": item.display_main_tab_en or "—", "original_title_ar": item.main_tab, "parent_title": statement_name, "standard_code": standard_code, "sort_order": item.sort_order, "is_system": bool(item.is_active), "has_override": bool(item.display_main_tab_ar or item.display_main_tab_en or item.standard_code_override)})
            seen_main.add(main_key)
        sub_key = (statement_name, effective_main, effective_sub)
        if sub_key not in seen_sub:
            tree.append({"row_type": "sub", "statement_name": statement_name, "code": service._slug_code(statement_name, effective_main, effective_sub, prefix="SUB"), "title_ar": effective_sub, "title_en": item.display_sub_tab_en or "—", "original_title_ar": item.sub_tab, "parent_title": effective_main, "standard_code": standard_code, "sort_order": item.sort_order, "is_system": bool(item.is_active), "has_override": bool(item.display_sub_tab_ar or item.display_sub_tab_en or item.standard_code_override)})
            seen_sub.add(sub_key)
        tree.append({"row_type": "detail", "statement_name": item.statement_name, "code": service._slug_code(item.statement_name, item.main_tab, item.sub_tab, item.detail_tab, prefix="DET"), "title_ar": effective_detail, "title_en": item.display_detail_tab_en or "—", "original_title_ar": item.detail_tab, "parent_title": effective_sub, "standard_code": standard_code, "sort_order": item.sort_order, "is_system": bool(item.is_active), "has_override": bool(item.display_detail_tab_ar or item.display_detail_tab_en or item.standard_code_override)})
    return tree
