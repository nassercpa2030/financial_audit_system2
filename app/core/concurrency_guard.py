from __future__ import annotations

from datetime import datetime

from fastapi import HTTPException, status


def build_entity_concurrency_token(entity) -> str:
    updated_at = getattr(entity, 'updated_at', None)
    if updated_at is None:
        return ''
    if isinstance(updated_at, datetime):
        return updated_at.isoformat()
    return str(updated_at)


def assert_entity_write_freshness(entity, supplied_token: str | None, *, entity_label: str = 'العنصر') -> str:
    expected = build_entity_concurrency_token(entity)
    actual = str(supplied_token or '').strip()
    if not expected:
        return actual
    if not actual:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f'تم فتح {entity_label} على نسخة قديمة أو بدون رمز تزامن. حدّث الصفحة ثم أعد المحاولة.',
        )
    if actual != expected:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f'تم تعديل {entity_label} من مستخدم أو عملية أخرى. حدّث الصفحة ثم أعد المحاولة حتى لا تُفقد التعديلات.',
        )
    return actual
