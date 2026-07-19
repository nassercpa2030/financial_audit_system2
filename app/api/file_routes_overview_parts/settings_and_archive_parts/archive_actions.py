from __future__ import annotations

from pathlib import Path

from fastapi import Form, HTTPException, Query, Request, status
from fastapi.responses import FileResponse, RedirectResponse

from app.core.storage_paths import resolve_existing_upload_path
from app.api.file_routes_overview_parts.shared import render_file_workspace

from .common import assert_file_write_request_freshness, record_file_audit_event, resolve_changed_by_label, service_user_and_file_scope


def archive_file_retention(
    request: Request,
    file_id: int,
    redirect_to: str = Form(''),
    acting_user_id: str = Form(''),
    file_updated_at: str = Form(''),
):
    with service_user_and_file_scope(request, file_id, acting_user_id, operation='files.archive.retention') as (service, current_user, effective_acting_user_id, engagement_file, auth_redirect):
        if auth_redirect is not None:
            return auth_redirect
        assert_file_write_request_freshness(engagement_file, file_updated_at)
        try:
            service.archive_trial_balance_retention(
                engagement_file,
                changed_by_label=resolve_changed_by_label(current_user),
            )
            record_file_audit_event(
                service.repository.session,
                request=request,
                current_user=current_user,
                engagement_file=engagement_file,
                area_key='file_archive',
                action_key='archive_retention',
                summary='أرشفة الملف والاحتفاظ بآخر نسخة ميزان',
            )
            target = redirect_to.strip() or f'/files/{file_id}/overview'
            return RedirectResponse(url=target, status_code=status.HTTP_303_SEE_OTHER)
        except ValueError as exc:
            return render_file_workspace(
                request,
                service,
                file_id=file_id,
                active_section='overview',
                current_user=current_user,
                effective_acting_user_id=effective_acting_user_id,
                errors=[str(exc)],
            )



def reopen_file_archive(
    request: Request,
    file_id: int,
    redirect_to: str = Form(''),
    acting_user_id: str = Form(''),
    file_updated_at: str = Form(''),
):
    with service_user_and_file_scope(request, file_id, acting_user_id, operation='files.archive.reopen') as (service, current_user, _effective_acting_user_id, engagement_file, auth_redirect):
        if auth_redirect is not None:
            return auth_redirect
        assert_file_write_request_freshness(engagement_file, file_updated_at)
        service.reopen_trial_balance_retention(
            engagement_file,
            changed_by_label=resolve_changed_by_label(current_user),
        )
        record_file_audit_event(
            service.repository.session,
            request=request,
            current_user=current_user,
            engagement_file=engagement_file,
            area_key='file_archive',
            action_key='reopen_archive',
            summary='إعادة فتح ملف مؤرشف',
        )
        target = redirect_to.strip() or f'/files/{file_id}/overview'
        return RedirectResponse(url=target, status_code=status.HTTP_303_SEE_OTHER)



def file_archive_page(request: Request, file_id: int, acting_user_id: int | None = Query(default=None)):
    with service_user_and_file_scope(request, file_id, acting_user_id, operation='files.archive.page') as (service, current_user, effective_acting_user_id, _engagement_file, auth_redirect):
        if auth_redirect is not None:
            return auth_redirect
        return render_file_workspace(
            request,
            service,
            file_id=file_id,
            active_section='overview',
            current_user=current_user,
            effective_acting_user_id=effective_acting_user_id,
            active_subpage_override='archive',
        )



def download_file_archive_asset(request: Request, file_id: int, asset_key: str, acting_user_id: int | None = Query(default=None)):
    with service_user_and_file_scope(request, file_id, acting_user_id, operation='files.archive.download_asset') as (service, current_user, _effective_acting_user_id, engagement_file, auth_redirect):
        if auth_redirect is not None:
            return auth_redirect
        current_version = service.get_current_trial_balance_version(file_id)
        relative_name = None
        download_name = None
        if asset_key == 'manifest':
            relative_name = engagement_file.trial_balance_archive_manifest_name
        elif asset_key == 'final-json':
            relative_name = engagement_file.trial_balance_final_json_name
        elif asset_key == 'supporting-archive':
            relative_name = engagement_file.trial_balance_supporting_archive_name
        elif asset_key == 'current-original' and current_version is not None:
            relative_name = current_version.stored_filename
            download_name = Path(relative_name or '').name
        else:
            raise HTTPException(status_code=404, detail='الملف المطلوب غير موجود داخل الأرشيف.')
        if not relative_name:
            raise HTTPException(status_code=404, detail='الملف المطلوب غير متوفر.')
        target = resolve_existing_upload_path(relative_name, search_roots=[])
        if target is None or not target.exists() or not target.is_file():
            raise HTTPException(status_code=404, detail='تعذر العثور على الملف المؤرشف على القرص.')
        return FileResponse(path=target, filename=download_name or target.name)
