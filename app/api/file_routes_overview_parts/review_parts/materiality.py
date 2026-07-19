from __future__ import annotations

from fastapi import Form, Request, status
from fastapi.responses import RedirectResponse

from .common import assert_file_write_request_freshness, permitted_file_context_scope, record_file_audit_event


def save_review_materiality(
    request: Request,
    file_id: int,
    benchmark: str = Form('profit_before_tax'),
    percentage: str = Form('5'),
    manual_base: str = Form('0'),
    performance_percent: str = Form('75'),
    approval_note: str = Form(''),
    qualitative_note: str = Form(''),
    turn_loss_to_profit: str = Form('0'),
    loan_covenants: str = Form('0'),
    related_parties: str = Form('0'),
    regulatory: str = Form('0'),
    high_risk: str = Form('0'),
    acting_user_id: str = Form(''),
    file_updated_at: str = Form(''),
):
    with permitted_file_context_scope(request, file_id, acting_user_id) as (service, current_user, _effective_acting_user_id, engagement_file):
        assert_file_write_request_freshness(engagement_file, file_updated_at)
        workspace = service.get_statements_workspace(engagement_file)
        materiality = service.review_service.get_materiality(engagement_file, statements_workspace=workspace)
        selected_benchmark = benchmark if benchmark in materiality['benchmark_cards'] else 'profit_before_tax'
        base_value = float(manual_base or 0.0) if selected_benchmark == 'manual' else float(materiality['benchmark_cards'][selected_benchmark]['value'] or 0.0)
        pct = float(percentage or 0.0)
        overall = base_value * pct / 100.0 if base_value and pct else 0.0
        perf_pct = float(performance_percent or 0.0)
        performance_materiality = overall * perf_pct / 100.0 if overall and perf_pct else 0.0
        service.review_service.save_materiality(
            engagement_file,
            benchmark=selected_benchmark,
            percentage=pct,
            manual_base=float(manual_base or 0.0),
            performance_percent=perf_pct,
            overall_materiality=overall,
            performance_materiality=performance_materiality,
            approval_note=approval_note,
            qualitative_flags={
                'turn_loss_to_profit': turn_loss_to_profit in {'1', 'true', 'on'},
                'loan_covenants': loan_covenants in {'1', 'true', 'on'},
                'related_parties': related_parties in {'1', 'true', 'on'},
                'regulatory': regulatory in {'1', 'true', 'on'},
                'high_risk': high_risk in {'1', 'true', 'on'},
            },
            qualitative_note=qualitative_note,
            current_user=current_user,
        )
        record_file_audit_event(service.repository.session, request=request, current_user=current_user, engagement_file=engagement_file, area_key='review', action_key='materiality', summary='حفظ الأهمية النسبية', details={'benchmark': selected_benchmark})
        return RedirectResponse(url=f'/files/{file_id}/review/materiality', status_code=status.HTTP_303_SEE_OTHER)
