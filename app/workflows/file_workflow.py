from __future__ import annotations

from app.models.engagement_file import EngagementFile


class FileWorkflow:
    """مسار الملف المركزي. نستخدمه للتحقق من الحالات الحالية والانتقالات المسموحة."""

    STATUS_LABELS = {
        "draft": "مسودة أولية",
        "in_progress": "قيد العمل",
        "under_review": "تحت المراجعة",
        "closed": "مغلق",
    }

    TRANSITIONS = {
        "draft": {"draft", "in_progress", "closed"},
        "in_progress": {"in_progress", "under_review", "draft", "closed"},
        "under_review": {"under_review", "in_progress", "closed"},
        "closed": {"closed", "under_review"},
    }

    ALLOWED_STATUSES = set(STATUS_LABELS.keys())

    @classmethod
    def validate_initial_status(cls, status: str) -> str:
        if status not in cls.ALLOWED_STATUSES:
            raise ValueError("حالة الملف غير معروفة.")
        return status

    @classmethod
    def get_status_label(cls, engagement_file: EngagementFile) -> str:
        return cls.get_status_label_by_code(getattr(engagement_file, "file_status", "draft"))

    @classmethod
    def get_status_label_by_code(cls, status_code: str) -> str:
        return cls.STATUS_LABELS.get(status_code, status_code)

    @classmethod
    def get_status_options(cls) -> list[tuple[str, str]]:
        return [(code, cls.get_status_label_by_code(code)) for code in cls.STATUS_LABELS]

    @classmethod
    def can_transition(cls, current_status: str, target_status: str) -> bool:
        if current_status not in cls.ALLOWED_STATUSES or target_status not in cls.ALLOWED_STATUSES:
            return False
        return target_status in cls.TRANSITIONS.get(current_status, set())

    @classmethod
    def validate_transition(cls, current_status: str, target_status: str) -> str:
        cls.validate_initial_status(current_status)
        cls.validate_initial_status(target_status)
        if not cls.can_transition(current_status, target_status):
            raise ValueError("الانتقال بين حالتي الملف غير مسموح به.")
        return target_status
