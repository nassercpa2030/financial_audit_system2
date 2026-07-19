from __future__ import annotations

from sqlalchemy import select

from ..base import SessionLocal

PREFIX_REGISTRY_SEED = [
    ("identity", "users", "USR", "المستخدمون"),
    ("identity", "roles", "ROL", "الأدوار"),
    ("identity", "audit_teams", "TEM", "الفرق"),
    ("identity", "clients", "CLI", "العملاء"),
    ("identity", "engagement_files", "FIL", "الملفات"),
    ("accounting", "trial_balance_versions", "TBL", "إصدارات ميزان المراجعة"),
    ("classification", "classification_paths", "DEF", "تعريفات ومسارات التبويب"),
    ("classification", "classification_memory", "MEM", "ذاكرة التبويب"),
    ("classification", "standardized_account_memory", "SAM", "ذاكرة النموذج المعياري"),
    ("system", "technical_change_logs", "CHG", "سجل التغييرات الفنية"),
    ("system", "audit_events", "AUD", "سجل الأحداث التشغيلية"),
    ("system", "code_prefix_registry", "PFX", "سجل بادئات الأكواد"),
    ("reporting", "statements", "STM", "القوائم"),
    ("reporting", "statement_lines", "STL", "سطور القوائم"),
    ("reporting", "notes", "NOT", "الإيضاحات"),
    ("reporting", "note_sections", "NTS", "أقسام الإيضاحات"),
    ("reporting", "note_lines", "NTL", "سطور الإيضاحات"),
    ("reporting", "reports", "REP", "التقارير"),
    ("policy", "policies", "POL", "السياسات"),
    ("opinion", "opinions", "OPN", "الرأي"),
]


def seed_prefix_registry() -> None:
    from app.models.system_registry import CodePrefixRegistry

    session = SessionLocal()
    try:
        existing = {item.entity_name: item for item in session.scalars(select(CodePrefixRegistry)).all()}
        for domain_key, entity_name, prefix, description in PREFIX_REGISTRY_SEED:
            row = existing.get(entity_name)
            if row is None:
                row = CodePrefixRegistry(domain_key=domain_key, entity_name=entity_name, prefix=prefix, description=description, is_active=True)
                session.add(row)
            else:
                row.domain_key = domain_key
                row.prefix = prefix
                row.description = description
                row.is_active = True
        session.commit()
    finally:
        session.close()
