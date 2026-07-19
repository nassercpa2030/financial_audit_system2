from __future__ import annotations

from datetime import datetime
from typing import Any

COUNTRY_LABELS = {
    "SA": "السعودية",
    "AE": "الإمارات",
    "EG": "مصر",
    "GB": "المملكة المتحدة",
    "US": "الولايات المتحدة",
}

FRAMEWORK_LABELS = {
    "SOCPA_IFRS": "المعايير الدولية المعتمدة من SOCPA",
    "SOCPA_IFRS_SME": "معايير المنشآت الصغيرة والمتوسطة المعتمدة من SOCPA",
    "IFRS": "المعايير الدولية للتقارير المالية (IFRS)",
    "LOCAL_GAAP": "المعايير المحلية",
}

TAX_PROFILE_LABELS = {
    "zakat": "زكاة",
    "income_tax": "ضريبة دخل",
    "mixed": "زكاة + ضريبة دخل",
    "withholding_only": "ضريبة استقطاع فقط",
    "none": "بدون ملف ضريبي",
}

RETAINED_EARNINGS_METHOD_LABELS = {
    "after_zakat_direct": "بعد الزكاة مباشرة",
    "before_zakat_with_zakat_liability": "قبل الزكاة مع إثبات الزكاة في الخصوم",
}

LANGUAGE_LABELS = {
    "ar": "العربية",
    "en": "الإنجليزية",
}

ARCHIVE_STATUS_LABELS = {
    "live": "حي",
    "archived": "مؤرشف",
}

STORAGE_MODE_LABELS = {
    "none": "غير متوفر",
    "live": "ملف تشغيل حي",
    "archived": "مؤرشف",
    "archived_gzip": "مؤرشف مع أصل مضغوط",
}

EXTERNAL_SYSTEM_LABELS = {
    "": "بدون ربط خارجي",
    None: "بدون ربط خارجي",
    "odoo": "Odoo",
    "manual": "مرجع خارجي يدوي",
    "other": "نظام خارجي آخر",
}

EXTERNAL_REFERENCE_TYPE_LABELS = {
    "": "غير محدد",
    None: "غير محدد",
    "sale_order": "أمر بيع",
    "project": "مشروع",
    "customer": "عميل خارجي",
    "manual": "مرجع يدوي",
}

SERVICE_TYPE_LABELS = {
    "": "غير محدد",
    None: "غير محدد",
    "external_audit": "مراجعة خارجية",
    "zakat_review": "زكاة/ضرائب",
    "advisory": "استشارات",
    "other": "خدمة أخرى",
}

SYNC_STATUS_LABELS = {
    "": "غير مربوط",
    None: "غير مربوط",
    "draft": "تهيئة أولية",
    "pending": "بانتظار المزامنة",
    "synced": "متزامن",
    "failed": "فشل آخر تزامن",
}


def human_label(value: Any, mapping: dict[Any, str], fallback: str = "—") -> str:
    key = value if value not in (None, "") else value
    label = mapping.get(key)
    if label:
        return label
    text = str(value or "").strip()
    return text or fallback


def format_dt(value: datetime | None, fallback: str = "—") -> str:
    if value is None:
        return fallback
    try:
        return value.strftime("%Y-%m-%d %H:%M")
    except Exception:
        return fallback
