from __future__ import annotations

from datetime import datetime

from fastapi import Form, Request, status
from fastapi.responses import RedirectResponse

from app.api.file_routes_overview_parts.shared import render_file_workspace

from .common import assert_file_write_request_freshness, record_file_audit_event, service_user_and_file_scope


def update_file_comparison_visibility(
    request: Request,
    file_id: int,
    show_comparative_columns: str = Form('0'),
    redirect_to: str = Form(''),
    acting_user_id: str = Form(''),
    file_updated_at: str = Form(''),
):
    with service_user_and_file_scope(request, file_id, acting_user_id, operation='files.profile.comparison_visibility') as (service, current_user, _effective_acting_user_id, engagement_file, auth_redirect):
        if auth_redirect is not None:
            return auth_redirect
        assert_file_write_request_freshness(engagement_file, file_updated_at)
        enabled = str(show_comparative_columns).strip().lower() in {'1', 'true', 'on', 'yes'}
        service.set_file_comparison_visibility(engagement_file, enabled=enabled)
        record_file_audit_event(
            service.repository.session,
            request=request,
            current_user=current_user,
            engagement_file=engagement_file,
            area_key='file_settings',
            action_key='comparison_visibility',
            summary='تحديث إظهار الأعمدة المقارنة',
            details={'enabled': enabled},
        )
        target = redirect_to.strip() or f'/files/{file_id}/overview'
        return RedirectResponse(url=target, status_code=status.HTTP_303_SEE_OTHER)



def update_file_reporting_profile(
    request: Request,
    file_id: int,
    country_code: str = Form('SA'),
    reporting_framework: str = Form('SOCPA_IFRS'),
    tax_profile: str = Form('zakat'),
    retained_earnings_method: str = Form('after_zakat_direct'),
    report_language: str = Form('ar'),
    system_language: str = Form('ar'),
    zakat_period_mode: str = Form('normal'),
    zakat_period_start_override: str = Form(''),
    external_system: str = Form(''),
    external_reference_type: str = Form(''),
    external_reference_id: str = Form(''),
    external_service_type: str = Form('external_audit'),
    external_sync_status: str = Form('draft'),
    progress_percent: str = Form('0'),
    redirect_to: str = Form(''),
    acting_user_id: str = Form(''),
    file_updated_at: str = Form(''),
):
    with service_user_and_file_scope(request, file_id, acting_user_id, operation='files.profile.reporting_profile') as (service, current_user, _effective_acting_user_id, engagement_file, auth_redirect):
        if auth_redirect is not None:
            return auth_redirect
        assert_file_write_request_freshness(engagement_file, file_updated_at)
        parsed_zakat_period_start = None
        if zakat_period_start_override.strip():
            try:
                parsed_zakat_period_start = datetime.strptime(
                    zakat_period_start_override.strip(),
                    '%Y-%m-%d',
                ).date()
            except ValueError:
                parsed_zakat_period_start = None
        service.set_file_reporting_profile(
            engagement_file,
            country_code=country_code,
            reporting_framework=reporting_framework,
            tax_profile=tax_profile,
            retained_earnings_method=retained_earnings_method,
            report_language=report_language,
            system_language=system_language,
            zakat_period_mode=zakat_period_mode,
            zakat_period_start_override=parsed_zakat_period_start,
            external_system=external_system,
            external_reference_type=external_reference_type,
            external_reference_id=external_reference_id,
            external_service_type=external_service_type,
            external_sync_status=external_sync_status,
            progress_percent=int(progress_percent) if str(progress_percent).strip().isdigit() else 0,
        )
        record_file_audit_event(
            service.repository.session,
            request=request,
            current_user=current_user,
            engagement_file=engagement_file,
            area_key='file_settings',
            action_key='reporting_profile',
            summary='تحديث ملف الإعدادات والتقرير',
            details={
                'reporting_framework': reporting_framework,
                'tax_profile': tax_profile,
                'report_language': report_language,
                'system_language': system_language,
            },
        )
        target = redirect_to.strip() or f'/files/{file_id}/profile'
        return RedirectResponse(url=target, status_code=status.HTTP_303_SEE_OTHER)



def save_file_partners(
    request: Request,
    file_id: int,
    partner_name: list[str] = Form(default=[]),
    partner_ratio: list[str] = Form(default=[]),
    redirect_to: str = Form(''),
    acting_user_id: str = Form(''),
    file_updated_at: str = Form(''),
):
    with service_user_and_file_scope(request, file_id, acting_user_id, operation='files.profile.partners') as (service, current_user, effective_acting_user_id, engagement_file, auth_redirect):
        if auth_redirect is not None:
            return auth_redirect

        assert_file_write_request_freshness(engagement_file, file_updated_at)
        entries: list[dict[str, str | float]] = []
        errors: list[str] = []
        for index, name in enumerate(partner_name):
            ratio_raw = partner_ratio[index] if index < len(partner_ratio) else ''
            clean_name = (name or '').strip()
            clean_ratio = (ratio_raw or '').strip()
            if not clean_name and not clean_ratio:
                continue
            if not clean_name:
                errors.append(f'اسم الشريك مطلوب في الصف {index + 1}.')
                continue
            try:
                ratio_value = float(clean_ratio.replace('%', '').strip())
            except Exception:
                errors.append(f'نسبة الشريك في الصف {index + 1} غير صحيحة.')
                continue
            if ratio_value < 0:
                errors.append(f'نسبة الشريك في الصف {index + 1} يجب أن تكون موجبة أو صفرًا.')
                continue
            entries.append({'name': clean_name, 'ratio': ratio_value})

        total_ratio = sum(float(item['ratio']) for item in entries)
        if entries and abs(total_ratio - 100.0) > 0.0001:
            errors.append(f'إجمالي نسب الشركاء يجب أن يساوي 100%، والإجمالي الحالي = {total_ratio:g}%.')

        if errors:
            return render_file_workspace(
                request,
                service,
                file_id=file_id,
                active_section='overview',
                current_user=current_user,
                effective_acting_user_id=effective_acting_user_id,
                errors=errors,
                active_subpage_override='partners',
            )

        service.set_partner_entries(engagement_file, entries)
        record_file_audit_event(
            service.repository.session,
            request=request,
            current_user=current_user,
            engagement_file=engagement_file,
            area_key='file_settings',
            action_key='partners',
            summary='تحديث بيانات الشركاء',
            details={'count': len(entries)},
        )
        target = redirect_to.strip() or f'/files/{file_id}/partners'
        return RedirectResponse(url=target, status_code=status.HTTP_303_SEE_OTHER)
