from __future__ import annotations

from app.core.public_codes import assign_public_code
from app.core.runtime_safety import managed_write, persist_entity
from app.models.classification_schema import ClassificationPath


class ClassificationPathRepositoryMixin:
    def list_classification_paths(self) -> list[ClassificationPath]:
        return self._list_all_classification_paths()

    def classification_path_exists(self, statement_name: str, main_tab: str, sub_tab: str, detail_tab: str) -> bool:
        statement_name = str(statement_name or '').strip()
        main_tab = str(main_tab or '').strip()
        sub_tab = str(sub_tab or '').strip()
        detail_tab = str(detail_tab or '').strip()
        if not all([statement_name, main_tab, sub_tab, detail_tab]):
            return False
        return self.repository.session.query(ClassificationPath).filter(
            ClassificationPath.statement_name == statement_name,
            ClassificationPath.main_tab == main_tab,
            ClassificationPath.sub_tab == sub_tab,
            ClassificationPath.detail_tab == detail_tab,
        ).first() is not None

    def resolve_or_create_classification_path(self, *, statement_name: str, main_tab: str, sub_tab: str, detail_tab: str, allow_create_detail: bool = False) -> int | None:
        statement_name = str(statement_name or '').strip()
        main_tab = str(main_tab or '').strip()
        sub_tab = str(sub_tab or '').strip()
        detail_tab = str(detail_tab or '').strip()
        if not all([statement_name, main_tab, sub_tab, detail_tab]):
            return None
        existing = self.repository.session.query(ClassificationPath).filter(
            ClassificationPath.statement_name == statement_name,
            ClassificationPath.main_tab == main_tab,
            ClassificationPath.sub_tab == sub_tab,
            ClassificationPath.detail_tab == detail_tab,
        ).first()
        if existing is not None:
            return existing.id
        if not allow_create_detail:
            return None
        parent_exists = self.repository.session.query(ClassificationPath).filter(
            ClassificationPath.statement_name == statement_name,
            ClassificationPath.main_tab == main_tab,
            ClassificationPath.sub_tab == sub_tab,
        ).first()
        if parent_exists is None:
            return None
        new_item = ClassificationPath(
            statement_name=statement_name,
            main_tab=main_tab,
            sub_tab=sub_tab,
            detail_tab=detail_tab,
            sort_order=(getattr(parent_exists, 'sort_order', 0) or 0) + 1,
            is_active=True,
        )
        with managed_write(self.repository.session, operation='classification_paths.resolve_or_create'):
            return persist_entity(
                self.repository.session,
                new_item,
                assign_public_code_fn=assign_public_code,
            ).id

    def create_or_update_classification_path_from_settings(self, *, statement_name: str, main_tab: str, sub_tab: str, detail_tab: str, path_id: str | None = None) -> ClassificationPath:
        statement_name = self.canonicalize_statement_tab_label(statement_name)
        main_tab = self.canonicalize_main_tab_label(main_tab)
        sub_tab = self.canonicalize_sub_tab_label(sub_tab)
        detail_tab = self.canonicalize_detail_tab_label(detail_tab)
        if not all([statement_name, main_tab, sub_tab, detail_tab]):
            raise ValueError('أكمل القائمة والمستوى الثاني والمستوى الثالث قبل الحفظ.')
        existing = self.repository.session.query(ClassificationPath).filter(
            ClassificationPath.statement_name == statement_name,
            ClassificationPath.main_tab == main_tab,
            ClassificationPath.sub_tab == sub_tab,
            ClassificationPath.detail_tab == detail_tab,
        ).first()
        parsed_id = int(path_id) if str(path_id or '').strip().isdigit() else None
        if existing is not None and (parsed_id is None or existing.id != parsed_id):
            raise ValueError('هذا المسار موجود مسبقًا داخل تعريفات التبويب.')
        with managed_write(self.repository.session, operation='classification_paths.create_or_update_from_settings'):
            if parsed_id:
                item = self.repository.session.query(ClassificationPath).filter(ClassificationPath.id == parsed_id).first()
                if item is None:
                    raise ValueError('تعذر العثور على المسار المطلوب تعديله.')
                item.statement_name = statement_name
                item.main_tab = main_tab
                item.sub_tab = sub_tab
                item.detail_tab = detail_tab
                item.is_active = True
                return persist_entity(self.repository.session, item)
            item = ClassificationPath(
                statement_name=statement_name,
                main_tab=main_tab,
                sub_tab=sub_tab,
                detail_tab=detail_tab,
                sort_order=0,
                is_active=True,
            )
            return persist_entity(
                self.repository.session,
                item,
                assign_public_code_fn=assign_public_code,
            )

    def toggle_classification_path(self, *, path_id: str, is_active: bool) -> ClassificationPath:
        parsed_id = int(path_id) if str(path_id or '').strip().isdigit() else 0
        item = self.repository.session.query(ClassificationPath).filter(ClassificationPath.id == parsed_id).first()
        if item is None:
            raise ValueError('تعذر العثور على المسار المطلوب.')
        item.is_active = bool(is_active)
        with managed_write(self.repository.session, operation='classification_paths.toggle'):
            return persist_entity(self.repository.session, item)

    def _list_all_classification_paths(self) -> list[ClassificationPath]:
        statement = (
            self.repository.session.query(ClassificationPath)
            .order_by(
                ClassificationPath.statement_name.asc(),
                ClassificationPath.main_tab.asc(),
                ClassificationPath.sub_tab.asc(),
                ClassificationPath.sort_order.asc(),
                ClassificationPath.id.asc(),
            )
        )
        return list(statement.all())

    def _list_active_classification_paths(self) -> list[ClassificationPath]:
        statement = (
            self.repository.session.query(ClassificationPath)
            .filter(ClassificationPath.is_active.is_(True))
            .order_by(ClassificationPath.sort_order.asc(), ClassificationPath.id.asc())
        )
        return list(statement.all())
