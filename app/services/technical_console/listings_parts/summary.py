from __future__ import annotations

from typing import Any

from sqlalchemy import func, select

from app.models.access_control import AuditTeam, User
from app.models.client import Client
from app.models.classification_memory import ClassificationMemory
from app.models.engagement_file import EngagementFile
from app.models.system_registry import CodePrefixRegistry, TechnicalChangeLog
from app.models.trial_balance_version import TrialBalanceVersion


def get_summary_cards(service) -> list[dict[str, Any]]:
    return [
        {"label": "المستخدمون", "value": service.session.scalar(select(func.count(User.id))) or 0, "icon": "users"},
        {"label": "الفرق", "value": service.session.scalar(select(func.count(AuditTeam.id))) or 0, "icon": "users-group"},
        {"label": "العملاء", "value": service.session.scalar(select(func.count(Client.id))) or 0, "icon": "building-bank"},
        {"label": "الملفات", "value": service.session.scalar(select(func.count(EngagementFile.id))) or 0, "icon": "folder"},
        {"label": "إصدارات الميزان", "value": service.session.scalar(select(func.count(TrialBalanceVersion.id))) or 0, "icon": "file-spreadsheet"},
        {"label": "مسارات التبويب", "value": service.session.scalar(select(func.count(ClassificationMemory.id))) or 0, "icon": "hierarchy-3"},
        {"label": "سجل الأكواد", "value": service.session.scalar(select(func.count(CodePrefixRegistry.id))) or 0, "icon": "binary-tree-2"},
        {"label": "سجل التغييرات", "value": service.session.scalar(select(func.count(TechnicalChangeLog.id))) or 0, "icon": "history"},
    ]
