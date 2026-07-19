from __future__ import annotations

from sqlalchemy import select

from ..base import SessionLocal


def backfill_classification_memory_path_ids() -> None:
    from app.models.classification_memory import ClassificationMemory
    from app.models.classification_schema import ClassificationPath

    session = SessionLocal()
    try:
        rows = session.scalars(select(ClassificationMemory).where(ClassificationMemory.classification_path_id.is_(None))).all()
        for row in rows:
            inferred_statement = 'غير مبوب'
            main_value = str(row.main_tab or '').strip()
            if main_value in {'الأصول', 'الخصوم', 'حقوق الملكية'}:
                inferred_statement = 'المركز المالي'
            elif main_value in {'الإيرادات', 'المصروفات'}:
                inferred_statement = 'قائمة الدخل'
            elif main_value == 'حسابات خارجية':
                inferred_statement = 'خارج القوائم'
            path = session.scalars(select(ClassificationPath).where(
                ClassificationPath.statement_name == inferred_statement,
                ClassificationPath.main_tab == row.main_tab,
                ClassificationPath.sub_tab == row.sub_tab,
                ClassificationPath.detail_tab == row.detail_tab,
            )).first()
            if path is not None:
                row.classification_path_id = path.id
        session.commit()
    finally:
        session.close()
