from __future__ import annotations

from .models import NoteDefinition, NoteGroupDefinition


FINANCIAL_POSITION_NOTES: tuple[NoteDefinition, ...] = (
    NoteDefinition(
        key="cash-and-cash-equivalents",
        title="النقدية وما يعادلها",
        statement_key="financial-position-notes",
        note_number=4,
        groups=(
            NoteGroupDefinition(key="banks", title="البنوك", detail_tabs=("بنوك",), statement_name="المركز المالي", main_tabs=("الأصول",), sub_tabs=("متداولة",), account_keywords=("بنك", "مصرف", "جاري")),
            NoteGroupDefinition(key="cash", title="النقد", detail_tabs=("نقدية",), statement_name="المركز المالي", main_tabs=("الأصول",), sub_tabs=("متداولة",), account_keywords=("صندوق", "نقد")),
            NoteGroupDefinition(key="custody", title="العهد", detail_tabs=("عهد",), statement_name="المركز المالي", main_tabs=("الأصول",), sub_tabs=("متداولة",), account_keywords=("عهد",)),
        ),
    ),
    NoteDefinition(
        key="trade-receivables",
        title="الذمم التجارية المدينة",
        statement_key="financial-position-notes",
        note_number=5,
        groups=(
            NoteGroupDefinition(key="trade-receivables", title="الذمم المدينة التجارية", detail_tabs=("عملاء",), statement_name="المركز المالي", main_tabs=("الأصول",), sub_tabs=("متداولة",)),
        ),
    ),
    NoteDefinition(
        key="other-receivables",
        title="الذمم المدينة الأخرى",
        statement_key="financial-position-notes",
        note_number=6,
        groups=(
            NoteGroupDefinition(key="advances", title="سلف وعهد", detail_tabs=("ذمم مدينة أخرى",), statement_name="المركز المالي", main_tabs=("الأصول",), sub_tabs=("متداولة",), account_keywords=("سلف", "عهد")),
            NoteGroupDefinition(key="prepayments", title="دفعات ومصاريف مدفوعة مقدمًا", detail_tabs=("ذمم مدينة أخرى", "مصروفات مدفوعة مقدمًا"), statement_name="المركز المالي", main_tabs=("الأصول",), sub_tabs=("متداولة",), account_keywords=("دفعة", "مقدم", "مورد")),
            NoteGroupDefinition(key="deposits", title="تأمينات وأرصدة مدينة أخرى", detail_tabs=("ذمم مدينة أخرى", "أصول متداولة أخرى"), statement_name="المركز المالي", main_tabs=("الأصول",), sub_tabs=("متداولة",), account_keywords=("تأمين", "ضمان")),
            NoteGroupDefinition(key="other-current-assets", title="أرصدة مدينة أخرى", detail_tabs=("ذمم مدينة أخرى", "أصول متداولة أخرى"), statement_name="المركز المالي", main_tabs=("الأصول",), sub_tabs=("متداولة",)),
        ),
    ),
    NoteDefinition(
        key="property-plant-equipment",
        title="الممتلكات والمنشآت والمعدات",
        statement_key="financial-position-notes",
        note_number=7,
        note_type="fixed_assets",
        groups=(
            NoteGroupDefinition(key="fixed-assets", title="الأصول الثابتة", detail_tabs=("أصول ثابتة",), statement_name="المركز المالي", main_tabs=("الأصول",), sub_tabs=("غير متداولة",)),
        ),
        description="إيضاح حركي مستقل لعرض التكلفة ومجمع الإهلاك والقيمة الدفترية.",
    ),
    NoteDefinition(
        key="trade-payables",
        title="الذمم التجارية الدائنة",
        statement_key="financial-position-notes",
        note_number=8,
        groups=(
            NoteGroupDefinition(key="suppliers", title="الموردون", detail_tabs=("موردون",), statement_name="المركز المالي", main_tabs=("الخصوم",), sub_tabs=("متداولة",)),
        ),
    ),
    NoteDefinition(
        key="other-payables",
        title="الذمم الدائنة والالتزامات الأخرى",
        statement_key="financial-position-notes",
        note_number=9,
        groups=(
            NoteGroupDefinition(key="accruals", title="مصروفات مستحقة", detail_tabs=("مصروفات مستحقة",), statement_name="المركز المالي", main_tabs=("الخصوم",), sub_tabs=("متداولة",)),
            NoteGroupDefinition(key="deferred-income", title="إيرادات مؤجلة", detail_tabs=("إيرادات مؤجلة",), statement_name="المركز المالي", main_tabs=("الخصوم",), sub_tabs=("متداولة",)),
            NoteGroupDefinition(key="other-liabilities", title="التزامات متداولة أخرى", detail_tabs=("التزامات متداولة أخرى",), statement_name="المركز المالي", main_tabs=("الخصوم",), sub_tabs=("متداولة",)),
        ),
    ),
    NoteDefinition(
        key="zakat-provision",
        title="مخصص الزكاة والضريبة",
        statement_key="financial-position-notes",
        note_number=10,
        note_type="zakat",
        groups=(
            NoteGroupDefinition(key="zakat", title="الزكاة والضريبة", detail_tabs=("زكاة وضريبة",), statement_name="المركز المالي", main_tabs=("الخصوم",), sub_tabs=("متداولة",)),
        ),
        description="إيضاح احتسابي مستقل لبناء الوعاء الزكوي وربطه بالفترة المالية.",
    ),
)
