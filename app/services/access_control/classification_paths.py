"""Classification path management extracted from AccessControlService."""
from __future__ import annotations

from app.models.classification_schema import ClassificationPath


class ClassificationPathManagementMixin:
    """Methods for classification path CRUD and form helpers."""

    def list_classification_paths(self):
        return self.repository.list_classification_paths()

    def get_classification_form_defaults(self) -> dict:
        return {'id': '', 'statement_name': 'المركز المالي', 'main_tab': '', 'sub_tab': '', 'detail_tab': '', 'sort_order': '', 'is_active': '1'}

    def get_classification_path_for_edit(self, path_id: int | None) -> ClassificationPath | None:
        if path_id is None:
            return None
        return self.repository.get_classification_path_by_id(path_id)

    def get_classification_form_data(self, item: ClassificationPath) -> dict:
        return {'id': str(item.id), 'statement_name': item.statement_name, 'main_tab': item.main_tab, 'sub_tab': item.sub_tab, 'detail_tab': item.detail_tab, 'sort_order': str(item.sort_order), 'is_active': '1' if item.is_active else '0'}

    def get_classification_statement_options(self) -> list[str]:
        existing = {item.statement_name for item in self.repository.list_classification_paths()}
        defaults = ['غير مبوب', 'المركز المالي', 'قائمة الدخل', 'خارج القوائم']
        return list(dict.fromkeys(defaults + sorted(existing)))

    def create_classification_path(self, *, statement_name: str, main_tab: str, sub_tab: str, detail_tab: str, sort_order: str | None = None, is_active: bool = True) -> ClassificationPath:
        statement_name = statement_name.strip(); main_tab = main_tab.strip(); sub_tab = sub_tab.strip(); detail_tab = detail_tab.strip()
        if not statement_name: raise ValueError('القائمة مطلوبة.')
        if not main_tab: raise ValueError('التصنيف الرئيسي مطلوب.')
        if not sub_tab: raise ValueError('المستوى الثاني مطلوب.')
        if not detail_tab: raise ValueError('المستوى الثالث مطلوب.')
        try: parsed_sort_order = int(str(sort_order or '0').strip() or '0')
        except ValueError as exc: raise ValueError('ترتيب العرض يجب أن يكون رقمًا صحيحًا.') from exc
        existing = self.repository.get_classification_path_by_signature(statement_name, main_tab, sub_tab, detail_tab)
        if existing is not None: raise ValueError('هذا المسار موجود بالفعل داخل شجرة التبويب.')
        item = ClassificationPath(statement_name=statement_name, main_tab=main_tab, sub_tab=sub_tab, detail_tab=detail_tab, sort_order=parsed_sort_order, is_active=is_active)
        return self.repository.create_classification_path(item)

    def update_classification_path(self, *, path_id: str, statement_name: str, main_tab: str, sub_tab: str, detail_tab: str, sort_order: str | None = None, is_active: bool = True) -> ClassificationPath:
        try: parsed_path_id = int(str(path_id).strip())
        except ValueError as exc: raise ValueError('معرّف مسار التبويب غير صحيح.') from exc
        item = self.repository.get_classification_path_by_id(parsed_path_id)
        if item is None: raise ValueError('مسار التبويب المطلوب غير موجود.')
        statement_name = statement_name.strip(); main_tab = main_tab.strip(); sub_tab = sub_tab.strip(); detail_tab = detail_tab.strip()
        if not statement_name or not main_tab or not sub_tab or not detail_tab: raise ValueError('جميع مستويات المسار مطلوبة.')
        try: parsed_sort_order = int(str(sort_order or '0').strip() or '0')
        except ValueError as exc: raise ValueError('ترتيب العرض يجب أن يكون رقمًا صحيحًا.') from exc
        existing = self.repository.get_classification_path_by_signature(statement_name, main_tab, sub_tab, detail_tab)
        if existing is not None and existing.id != item.id: raise ValueError('هذا المسار موجود بالفعل داخل شجرة التبويب.')
        item.statement_name = statement_name; item.main_tab = main_tab; item.sub_tab = sub_tab; item.detail_tab = detail_tab; item.sort_order = parsed_sort_order; item.is_active = is_active
        return self.repository.save_classification_path(item)
