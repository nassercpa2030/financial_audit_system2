from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class StandardReference:
    code: str
    name_ar: str
    scope: str
    note: str = ""


STANDARD_REFERENCES: list[StandardReference] = [
    StandardReference(code="IAS 1", name_ar="عرض القوائم المالية", scope="statement"),
    StandardReference(code="IAS 7", name_ar="قائمة التدفقات النقدية", scope="statement"),
    StandardReference(code="IAS 16", name_ar="العقارات والآلات والمعدات", scope="note"),
    StandardReference(code="IAS 38", name_ar="الأصول غير الملموسة", scope="note"),
    StandardReference(code="IFRS 18", name_ar="العرض والإفصاح في القوائم المالية", scope="statement"),
    StandardReference(code="ZAKAT-SA", name_ar="مرجع داخلي للزكاة", scope="note", note="مرجع داخلي مؤقت لحين اعتماد طبقة الزكاة التفصيلية."),
]

STATEMENT_STANDARD_MAP: dict[str, str] = {
    "المركز المالي": "IAS 1",
    "قائمة الدخل": "IFRS 18",
    "قائمة الربح أو الخسارة": "IFRS 18",
    "التدفقات النقدية": "IAS 7",
    "قائمة التدفقات النقدية": "IAS 7",
    "حقوق الملكية": "IAS 1",
    "قائمة التغيرات في حقوق الملكية": "IAS 1",
    "إيضاح الأصول الثابتة": "IAS 16",
    "إيضاح الأصول غير الملموسة": "IAS 38",
    "إيضاح الزكاة": "ZAKAT-SA",
}

DETAIL_STANDARD_HINTS: list[tuple[tuple[str, ...], str]] = [
    (("نقد", "بنوك", "صندوق", "تدفقات"), "IAS 7"),
    (("أصول ثابتة", "معدات", "آلات", "اثاث", "أثاث", "إهلاك"), "IAS 16"),
    (("غير ملموس", "برامج"), "IAS 38"),
    (("زكاة",), "ZAKAT-SA"),
]
