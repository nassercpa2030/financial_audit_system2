from __future__ import annotations

from collections.abc import Sequence

from sqlalchemy import select

from app.core.public_codes import assign_public_code
from app.core.runtime_safety import managed_write, persist_entity
from app.models.classification_schema import ClassificationPath


class AccessControlClassificationPathsMixin:
    def list_classification_paths(self) -> Sequence[ClassificationPath]:
        statement = select(ClassificationPath).order_by(ClassificationPath.sort_order.asc(), ClassificationPath.id.asc())
        return self.session.scalars(statement).all()

    def get_classification_path_by_id(self, path_id: int) -> ClassificationPath | None:
        statement = select(ClassificationPath).where(ClassificationPath.id == path_id)
        return self.session.scalars(statement).first()

    def get_classification_path_by_signature(self, statement_name: str, main_tab: str, sub_tab: str, detail_tab: str) -> ClassificationPath | None:
        statement = select(ClassificationPath).where(
            ClassificationPath.statement_name == statement_name,
            ClassificationPath.main_tab == main_tab,
            ClassificationPath.sub_tab == sub_tab,
            ClassificationPath.detail_tab == detail_tab,
        )
        return self.session.scalars(statement).first()

    def create_classification_path(self, path: ClassificationPath) -> ClassificationPath:
        with managed_write(self.session, operation='access_control_repository.create_classification_path'):
            return persist_entity(self.session, path, assign_public_code_fn=assign_public_code)

    def save_classification_path(self, path: ClassificationPath) -> ClassificationPath:
        with managed_write(self.session, operation='access_control_repository.save_classification_path'):
            return persist_entity(self.session, path, assign_public_code_fn=assign_public_code)
