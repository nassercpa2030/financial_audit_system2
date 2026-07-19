from __future__ import annotations

from app.localization.display_labels import (
    COUNTRY_LABELS,
    EXTERNAL_REFERENCE_TYPE_LABELS,
    EXTERNAL_SYSTEM_LABELS,
    FRAMEWORK_LABELS,
    LANGUAGE_LABELS,
    RETAINED_EARNINGS_METHOD_LABELS,
    SERVICE_TYPE_LABELS,
    SYNC_STATUS_LABELS,
    TAX_PROFILE_LABELS,
    format_dt,
    human_label,
)
from app.models.access_control import User
from app.models.engagement_file import EngagementFile
from app.repositories.access_control_repository import AccessControlRepository
from app.repositories.client_repository import ClientRepository
from app.services.file_service import FileService

ZAKAT_PERIOD_MODE_LABELS = {
    'normal': 'سنة عادية',
    'extended': 'سنة مطولة',
    'short': 'سنة قصيرة',
}

PROFILE_SELECT_OPTIONS = {
    "country_options": lambda: [(code, label) for code, label in COUNTRY_LABELS.items() if code],
    "framework_options": lambda: [(code, label) for code, label in FRAMEWORK_LABELS.items()],
    "tax_profile_options": lambda: [(code, label) for code, label in TAX_PROFILE_LABELS.items()],
    "retained_earnings_method_options": lambda: [(code, label) for code, label in RETAINED_EARNINGS_METHOD_LABELS.items()],
    "zakat_period_mode_options": lambda: [(code, label) for code, label in ZAKAT_PERIOD_MODE_LABELS.items()],
    "external_system_options": lambda: [("", "بدون ربط خارجي"), ("odoo", "Odoo"), ("manual", "مرجع يدوي"), ("other", "نظام خارجي آخر")],
    "external_reference_type_options": lambda: [("", "غير محدد"), ("sale_order", "أمر بيع"), ("project", "مشروع"), ("customer", "عميل خارجي"), ("manual", "مرجع يدوي")],
    "external_service_type_options": lambda: [("external_audit", "مراجعة خارجية"), ("zakat_review", "زكاة/ضرائب"), ("advisory", "استشارات"), ("other", "خدمة أخرى")],
    "external_sync_status_options": lambda: [("draft", "تهيئة أولية"), ("pending", "بانتظار المزامنة"), ("synced", "متزامن"), ("failed", "فشل آخر تزامن")],
}


def get_available_users(service: FileService) -> list[User]:
    access_repository = AccessControlRepository(service.repository.session)
    return list(access_repository.list_users())


def get_visibility_scope_label(current_user: User | None) -> str:
    if current_user is None:
        return 'كل الملفات بدون تطبيق نطاق الرؤية حتى الآن.'
    if current_user.role.code == 'system_admin':
        return 'يرى كل الملفات في النظام.'
    if current_user.role.code == 'reviewer':
        return 'يرى فقط الملفات التي أنشأها بنفسه.'
    if current_user.team:
        return f'يرى فقط ملفات فريق {current_user.team.name_ar}.'
    return 'لا يملك فريقًا مرتبطًا بعد، لذلك لن تظهر له ملفات فريقية.'


def get_common_file_context(
    service: FileService,
    current_user: User | None,
    acting_user_id: int | None,
    *,
    include_reference_lists: bool = True,
) -> dict:
    context = {
        'current_user': current_user,
        'acting_user_id': acting_user_id,
        'current_organization': getattr(current_user, 'organization', None),
        'visibility_scope_label': get_visibility_scope_label(current_user),
    }
    if include_reference_lists:
        context.update(
            {
                'available_users': get_available_users(service),
                'clients': list(ClientRepository(service.repository.session).list_clients()),
            }
        )
    return context


def _build_display_labels(engagement_file: EngagementFile) -> dict[str, str | int]:
    return {
        "country": human_label(getattr(engagement_file, "country_code", "SA"), COUNTRY_LABELS),
        "framework": human_label(getattr(engagement_file, "reporting_framework", "SOCPA_IFRS"), FRAMEWORK_LABELS),
        "tax_profile": human_label(getattr(engagement_file, "tax_profile", "zakat"), TAX_PROFILE_LABELS),
        "retained_earnings_method": human_label(getattr(engagement_file, "retained_earnings_method", "after_zakat_direct"), RETAINED_EARNINGS_METHOD_LABELS),
        "report_language": human_label(getattr(engagement_file, "report_language", "ar"), LANGUAGE_LABELS),
        "system_language": human_label(getattr(engagement_file, "system_language", "ar"), LANGUAGE_LABELS),
        "external_system": human_label(getattr(engagement_file, "external_system", None), EXTERNAL_SYSTEM_LABELS),
        "external_reference_type": human_label(getattr(engagement_file, "external_reference_type", None), EXTERNAL_REFERENCE_TYPE_LABELS),
        "external_service_type": human_label(getattr(engagement_file, "external_service_type", None), SERVICE_TYPE_LABELS),
        "external_sync_status": human_label(getattr(engagement_file, "external_sync_status", None), SYNC_STATUS_LABELS),
        "progress_percent": int(getattr(engagement_file, "progress_percent", 0) or 0),
        "external_last_sync_at": format_dt(getattr(engagement_file, "external_last_sync_at", None)),
        "zakat_period_mode": human_label(getattr(engagement_file, "zakat_period_mode", "normal"), ZAKAT_PERIOD_MODE_LABELS),
        "zakat_period_start_override": getattr(engagement_file, "zakat_period_start_override", None).isoformat() if getattr(engagement_file, "zakat_period_start_override", None) else "",
    }


def _empty_display_labels() -> dict[str, str | int]:
    return {
        "country": "—",
        "framework": "—",
        "tax_profile": "—",
        "retained_earnings_method": "—",
        "report_language": "—",
        "system_language": "—",
        "external_system": "—",
        "external_reference_type": "—",
        "external_service_type": "—",
        "external_sync_status": "—",
        "progress_percent": 0,
        "external_last_sync_at": "—",
        "zakat_period_mode": "—",
        "zakat_period_start_override": "",
    }
