from __future__ import annotations

from .models import NoteDefinition, NoteGroupDefinition


INCOME_STATEMENT_NOTES: tuple[NoteDefinition, ...] = (
    NoteDefinition(
        key="revenues",
        title="الإيرادات التشغيلية وغير التشغيلية",
        statement_key="income-statement-notes",
        note_number=12,
        groups=(
            NoteGroupDefinition(key="operating-revenue", title="الإيرادات التشغيلية", statement_name="قائمة الدخل", main_tabs=("الإيرادات",), sub_tabs=("إيرادات تشغيلية",)),
            NoteGroupDefinition(key="other-revenue", title="إيرادات أخرى", statement_name="قائمة الدخل", main_tabs=("الإيرادات",), sub_tabs=("إيرادات أخرى",)),
        ),
    ),
    NoteDefinition(
        key="cost-of-revenue",
        title="تكلفة المبيعات وتكلفة الإيرادات",
        statement_key="income-statement-notes",
        note_number=13,
        groups=(
            NoteGroupDefinition(key="cost-of-revenue", title="تكلفة الإيرادات", statement_name="قائمة الدخل", main_tabs=("المصروفات",), sub_tabs=("تكلفة المبيعات",)),
        ),
    ),
    NoteDefinition(
        key="administrative-expenses",
        title="المصروفات الإدارية والعامة",
        statement_key="income-statement-notes",
        note_number=14,
        groups=(
            NoteGroupDefinition(key="admin-expenses", title="المصروفات الإدارية والعمومية", statement_name="قائمة الدخل", main_tabs=("المصروفات",), sub_tabs=("مصروفات إدارية وعمومية",)),
        ),
    ),
    NoteDefinition(
        key="operating-expenses",
        title="المصروفات البيعية والتسويقية",
        statement_key="income-statement-notes",
        note_number=15,
        groups=(
            NoteGroupDefinition(key="operating-expenses", title="المصروفات البيعية والتسويقية", statement_name="قائمة الدخل", main_tabs=("المصروفات",), sub_tabs=("مصروفات تشغيلية",)),
        ),
    ),
    NoteDefinition(
        key="finance-costs",
        title="مصروفات التمويل والتكاليف المالية",
        statement_key="income-statement-notes",
        note_number=16,
        groups=(
            NoteGroupDefinition(key="finance-costs", title="تكاليف التمويل", statement_name="قائمة الدخل", main_tabs=("المصروفات",), sub_tabs=("مصروفات تمويلية",)),
        ),
    ),
    NoteDefinition(
        key="other-expenses",
        title="المصروفات غير التشغيلية الأخرى",
        statement_key="income-statement-notes",
        note_number=17,
        groups=(
            NoteGroupDefinition(key="other-expenses", title="مصروفات أخرى", statement_name="قائمة الدخل", main_tabs=("المصروفات",), sub_tabs=("مصروفات أخرى",)),
        ),
    ),
)
