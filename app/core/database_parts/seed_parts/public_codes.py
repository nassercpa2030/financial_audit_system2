from __future__ import annotations

from sqlalchemy import select

from app.core.public_codes import build_public_code

from ..base import SessionLocal
from ..translations import (
    translate_detail_tab_ar_to_en,
    translate_main_tab_ar_to_en,
    translate_sub_tab_ar_to_en,
)


def backfill_public_codes() -> None:
    from app.models.access_control import AuditTeam, Role, User
    from app.models.client import Client
    from app.models.engagement_file import EngagementFile
    from app.models.trial_balance_version import TrialBalanceVersion
    from app.models.classification_schema import ClassificationPath
    from app.models.classification_memory import ClassificationMemory
    from app.models.standardized_account_memory import StandardizedAccountMemory

    registry = [(User, 'USR'), (Role, 'ROL'), (AuditTeam, 'TEM'), (Client, 'CLI'), (EngagementFile, 'FIL'), (TrialBalanceVersion, 'TBL'), (ClassificationPath, 'DEF'), (ClassificationMemory, 'MEM'), (StandardizedAccountMemory, 'SAM')]
    session = SessionLocal()
    try:
        for model, prefix in registry:
            rows = session.scalars(select(model).where(getattr(model, 'public_code').is_(None))).all()
            for row in rows:
                row.public_code = build_public_code(prefix, row.id)
        session.commit()
    finally:
        session.close()


def backfill_classification_english_labels() -> None:
    from app.models.classification_schema import ClassificationPath

    session = SessionLocal()
    try:
        rows = session.scalars(select(ClassificationPath)).all()
        for row in rows:
            if not row.display_main_tab_en:
                row.display_main_tab_en = translate_main_tab_ar_to_en(row.main_tab)
            if not row.display_sub_tab_en:
                row.display_sub_tab_en = translate_sub_tab_ar_to_en(row.sub_tab)
            if not row.display_detail_tab_en:
                row.display_detail_tab_en = translate_detail_tab_ar_to_en(row.detail_tab)
        session.commit()
    finally:
        session.close()
