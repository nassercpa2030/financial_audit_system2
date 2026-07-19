from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request

from app.api.file_route_support import file_service_scope
from app.core.session_auth import resolve_current_user
from app.services.reporting.report_library_service import ReportLibraryService


router = APIRouter(prefix="/api/files", tags=["files"])


@router.post("/{file_id}/report-settings")
async def save_report_settings(request: Request, file_id: int, acting_user_id: int | None = None):
    payload = await request.json()

    with file_service_scope(operation="files.report_settings.save") as service:
        current_user, _effective_acting_user_id = resolve_current_user(
            request,
            service.repository.session,
            acting_user_id,
        )
        if current_user is None:
            raise HTTPException(status_code=401, detail="Authentication required")

        engagement_file = service.repository.get_by_id(
            file_id,
            organization_id=getattr(current_user, "organization_id", None),
        )
        if engagement_file is None:
            raise HTTPException(status_code=404, detail="File not found")
        if not service.can_view_file(current_user, engagement_file):
            raise HTTPException(status_code=403, detail="You do not have permission to access this file.")

        report_library_service = ReportLibraryService(service.repository.session)
        settings = report_library_service.update_settings(
            engagement_file,
            opinion_code=_clean_optional_code(payload.get("opinion_code")),
            opinion_basis_code=_clean_optional_code(payload.get("opinion_basis_code")),
            selected_policy_codes=_clean_code_list(payload.get("selected_policy_codes")),
            selected_note_codes=_clean_code_list(payload.get("selected_note_codes")),
            custom_overrides=_clean_overrides(payload.get("custom_overrides")),
        )

        return {
            "ok": True,
            "settings_id": settings.id,
            "template_code": settings.template_code,
        }


def _clean_optional_code(value) -> str | None:
    if value is None:
        return None
    cleaned = str(value).strip()
    return cleaned or None


def _clean_code_list(value) -> list[str]:
    if not isinstance(value, list):
        return []
    return [str(item).strip() for item in value if str(item).strip()]


def _clean_overrides(value) -> dict:
    if not isinstance(value, dict):
        return {}

    cleaned: dict[str, dict[str, str]] = {}

    for code, override in value.items():
        if not isinstance(override, dict):
            continue

        clean_code = str(code).strip()

        if not clean_code or "body_ar" not in override:
            continue

        body = str(
            override.get("body_ar") or ""
        ).strip()

        cleaned[clean_code] = {
            "body_ar": body
        }

    return cleaned
