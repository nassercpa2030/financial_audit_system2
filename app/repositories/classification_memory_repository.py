from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session

from app.core.public_codes import assign_public_code
from app.core.runtime_safety import managed_write, persist_entity

from app.models.classification_memory import ClassificationMemory
from app.models.classification_schema import ClassificationPath


class ClassificationMemoryRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_best_match(self, normalized_account_name: str, *, client_id: int | None = None) -> ClassificationMemory | None:
        if not normalized_account_name:
            return None

        if client_id is not None:
            statement = (
                select(ClassificationMemory)
                .where(
                    ClassificationMemory.normalized_account_name == normalized_account_name,
                    ClassificationMemory.client_id == client_id,
                )
                .order_by(desc(ClassificationMemory.accepted_count), desc(ClassificationMemory.usage_count), desc(ClassificationMemory.updated_at), desc(ClassificationMemory.id))
            )
            match = self.session.scalars(statement).first()
            if match is not None:
                return match

        statement = (
            select(ClassificationMemory)
            .where(
                ClassificationMemory.normalized_account_name == normalized_account_name,
                ClassificationMemory.client_id.is_(None),
            )
            .order_by(desc(ClassificationMemory.accepted_count), desc(ClassificationMemory.usage_count), desc(ClassificationMemory.updated_at), desc(ClassificationMemory.id))
        )
        return self.session.scalars(statement).first()

    def resolve_classification_path_id(self, *, statement_name: str | None, main_tab: str, sub_tab: str, detail_tab: str) -> int | None:
        inferred_statement = str(statement_name or '').strip()
        if not inferred_statement:
            if main_tab in {'الأصول', 'الخصوم', 'حقوق الملكية'}:
                inferred_statement = 'المركز المالي'
            elif main_tab in {'الإيرادات', 'المصروفات'}:
                inferred_statement = 'قائمة الدخل'
            elif main_tab == 'حسابات خارجية':
                inferred_statement = 'خارج القوائم'
            else:
                inferred_statement = 'غير مبوب'
        statement = select(ClassificationPath.id).where(
            ClassificationPath.statement_name == inferred_statement,
            ClassificationPath.main_tab == main_tab,
            ClassificationPath.sub_tab == sub_tab,
            ClassificationPath.detail_tab == detail_tab,
        )
        return self.session.scalar(statement)

    def get_or_create(self, *, normalized_account_name: str, main_tab: str, sub_tab: str, detail_tab: str, client_id: int | None, account_name_sample: str | None, statement_name: str | None = None, classification_path_id: int | None = None) -> ClassificationMemory:
        resolved_path_id = classification_path_id or self.resolve_classification_path_id(statement_name=statement_name, main_tab=main_tab, sub_tab=sub_tab, detail_tab=detail_tab)
        statement = select(ClassificationMemory).where(
            ClassificationMemory.normalized_account_name == normalized_account_name,
            ClassificationMemory.client_id == client_id,
            ClassificationMemory.classification_path_id == resolved_path_id,
        )
        entry = self.session.scalars(statement).first()
        if entry is None:
            entry = ClassificationMemory(
                normalized_account_name=normalized_account_name,
                main_tab=main_tab,
                sub_tab=sub_tab,
                detail_tab=detail_tab,
                classification_path_id=resolved_path_id,
                client_id=client_id,
                account_name_sample=(account_name_sample or '').strip() or None,
            )
            self.session.add(entry)
            self.session.flush()
            assign_public_code(entry)
        else:
            entry.main_tab = main_tab
            entry.sub_tab = sub_tab
            entry.detail_tab = detail_tab
            entry.classification_path_id = resolved_path_id
            if account_name_sample and not entry.account_name_sample:
                entry.account_name_sample = account_name_sample.strip()
        return entry

    def save(self, entry: ClassificationMemory) -> ClassificationMemory:
        with managed_write(self.session, operation='classification_memory_repository.save'):
            return persist_entity(self.session, entry, refresh=True)

    def count_for_client(self, client_id: int | None) -> int:
        statement = select(func.count(ClassificationMemory.id)).where(ClassificationMemory.client_id == client_id)
        return int(self.session.scalar(statement) or 0)
