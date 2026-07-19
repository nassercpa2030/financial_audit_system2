from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class IncomeCategoryRule:
    category: str
    section_label: str
    subsection_label: str
    bucket_key: str
    kind: str  # revenue | expense


CATEGORY_METADATA = {
    "operating": {"label": "فئة التشغيل (Operating)", "order": 1},
    "investing": {"label": "فئة الاستثمار (Investing)", "order": 2},
    "financing": {"label": "فئة التمويل (Financing)", "order": 3},
    "tax": {"label": "ضرائب الدخل (Income Taxes)", "order": 4},
    "discontinued": {"label": "العمليات المتوقفة", "order": 5},
}

DEFAULT_RULES: tuple[IncomeCategoryRule, ...] = (
    IncomeCategoryRule("operating", CATEGORY_METADATA["operating"]["label"], "إيرادات تشغيلية", "operating_revenue", "revenue"),
    IncomeCategoryRule("operating", CATEGORY_METADATA["operating"]["label"], "تكلفة المبيعات", "cost_of_revenue", "expense"),
    IncomeCategoryRule("operating", CATEGORY_METADATA["operating"]["label"], "مصروفات تشغيلية", "operating_expenses", "expense"),
    IncomeCategoryRule("operating", CATEGORY_METADATA["operating"]["label"], "مصروفات إدارية وعمومية", "administrative_expenses", "expense"),
    IncomeCategoryRule("investing", CATEGORY_METADATA["investing"]["label"], "إيرادات استثمارية", "investing_income", "revenue"),
    IncomeCategoryRule("investing", CATEGORY_METADATA["investing"]["label"], "مصروفات استثمارية", "investing_expenses", "expense"),
    IncomeCategoryRule("financing", CATEGORY_METADATA["financing"]["label"], "إيرادات تمويلية", "financing_income", "revenue"),
    IncomeCategoryRule("financing", CATEGORY_METADATA["financing"]["label"], "مصروفات تمويلية", "financing_expenses", "expense"),
    IncomeCategoryRule("tax", CATEGORY_METADATA["tax"]["label"], "مصروف الزكاة والضريبة", "tax_expense", "expense"),
    IncomeCategoryRule("discontinued", CATEGORY_METADATA["discontinued"]["label"], "نتائج العمليات المتوقفة", "discontinued_result", "revenue"),
)

INVESTING_KEYWORDS = (
    "فوائد ودائع",
    "فوائد مكتسبة",
    "استثمار",
    "زميلة",
    "عقار استثماري",
    "توزيعات أرباح مستلمة",
    "إيرادات استثمارية",
    "other revenue",
)
FINANCING_KEYWORDS = (
    "تمويل",
    "فوائد قروض",
    "فوائد بنكية",
    "lease",
    "إيجار تمويلي",
    "مصروفات تمويلية",
)
TAX_KEYWORDS = (
    "زكاة",
    "زكاه",
    "ضريبة",
    "ضريبه",
    "tax",
    "income tax",
)
DISCONTINUED_KEYWORDS = (
    "متوقفة",
    "متوقف",
    "discontinued",
)


def _text_pool(row: dict[str, Any]) -> str:
    return " | ".join(
        str(row.get(key) or "").strip().lower()
        for key in ("main_tab", "sub_tab", "detail_tab", "account_name", "account_display")
    )


def classify_income_row(row: dict[str, Any]) -> IncomeCategoryRule:
    main_tab = str(row.get("main_tab") or "").strip()
    sub_tab = str(row.get("sub_tab") or "").strip()
    pool = _text_pool(row)

    if any(token.lower() in pool for token in DISCONTINUED_KEYWORDS):
        return DEFAULT_RULES[9]
    if any(token.lower() in pool for token in TAX_KEYWORDS):
        return DEFAULT_RULES[8]
    if any(token.lower() in pool for token in FINANCING_KEYWORDS) or sub_tab == "مصروفات تمويلية":
        return DEFAULT_RULES[6] if main_tab == "الإيرادات" else DEFAULT_RULES[7]
    if any(token.lower() in pool for token in INVESTING_KEYWORDS) or sub_tab in {"إيرادات أخرى", "مصروفات أخرى"}:
        return DEFAULT_RULES[4] if main_tab == "الإيرادات" else DEFAULT_RULES[5]

    if main_tab == "الإيرادات":
        return DEFAULT_RULES[0]
    if sub_tab == "تكلفة المبيعات":
        return DEFAULT_RULES[1]
    if sub_tab == "مصروفات إدارية وعمومية":
        return DEFAULT_RULES[3]
    if sub_tab == "مصروفات تشغيلية":
        return DEFAULT_RULES[2]
    return DEFAULT_RULES[2]
