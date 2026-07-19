from __future__ import annotations

from fastapi import APIRouter, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from app.core.runtime_safety import managed_session
from app.core.session_auth import resolve_auth_state
from app.core.settings import settings
from app.services.technical_console_service import TechnicalConsoleService

router = APIRouter(prefix='/admin', tags=['technical'])
templates = Jinja2Templates(directory='templates')


@router.get('/technical')
def technical_console(request: Request, tab: str = 'definitions', edit_path_id: int | None = None):
    with managed_session(operation='technical.console') as session:
        auth_state = resolve_auth_state(request, session)
        service = TechnicalConsoleService(session)
        active_tab = tab if tab in {'definitions', 'users', 'teams', 'clients', 'files', 'versions', 'mappings', 'standardized-memory', 'archives', 'standards', 'prefixes', 'changes'} else 'definitions'
        context = {
            'active_tab': active_tab,
            'app_version': settings.APP_VERSION,
            'app_phase_title': settings.APP_PHASE_TITLE,
            'app_phase_summary': settings.APP_PHASE_SUMMARY,
            'app_next_step': settings.APP_NEXT_STEP,
            'summary_cards': service.get_summary_cards(),
            'tab_counts': service.get_tab_counts(),
            'definition_lines': service.list_definition_lines(),
            'users': service.list_users(),
            'teams': service.list_teams(),
            'clients': service.list_clients(),
            'files': service.list_files(),
            'versions': service.list_trial_balance_versions(),
            'mappings': service.list_classification_memory(),
            'standards': service.list_standards(),
            'standardized_memory': service.list_standardized_account_memory(),
            'archives': service.list_archived_files(),
            'prefixes': service.list_prefix_registry(),
            'change_logs': service.list_change_logs(),
            'classification_paths': service.list_classification_paths(),
            'roles': service.list_roles(),
            'edit_path': service.get_classification_path_for_edit(edit_path_id) if active_tab == 'definitions' else None,
            'current_user': auth_state.current_user,
            'current_organization': auth_state.current_organization,
        }
        return templates.TemplateResponse(request=request, name='admin/technical_console.html', context=context)


@router.post('/technical/definitions/{path_id}/update')
def update_technical_definition(
    path_id: int,
    display_main_tab_ar: str = Form(''),
    display_sub_tab_ar: str = Form(''),
    display_detail_tab_ar: str = Form(''),
    display_main_tab_en: str = Form(''),
    display_sub_tab_en: str = Form(''),
    display_detail_tab_en: str = Form(''),
    standard_code_override: str = Form(''),
    sort_order: int = Form(...),
    is_active: str | None = Form(None),
):
    with managed_session(operation='technical.update_definition') as session:
        service = TechnicalConsoleService(session)
        service.update_classification_path_overrides(
            path_id,
            {
                'display_main_tab_ar': display_main_tab_ar,
                'display_sub_tab_ar': display_sub_tab_ar,
                'display_detail_tab_ar': display_detail_tab_ar,
                'display_main_tab_en': display_main_tab_en,
                'display_sub_tab_en': display_sub_tab_en,
                'display_detail_tab_en': display_detail_tab_en,
                'standard_code_override': standard_code_override,
                'sort_order': sort_order,
                'is_active': is_active,
            },
            changed_by_label='Technical Console',
        )
        return RedirectResponse(url=f'/admin/technical?tab=definitions&edit_path_id={path_id}', status_code=303)


@router.post('/technical/refresh-definitions')
def refresh_definitions(request: Request):
    with managed_session(operation='technical.refresh_definitions') as session:
        auth_state = resolve_auth_state(request, session)
        # Implementation would refresh definitions
        return RedirectResponse(url='/admin/technical?tab=definitions', status_code=303)


@router.get('/technical/decision-engine')
def decision_engine_form(request: Request):
    """Decision engine interface form."""
    with managed_session(operation='technical.decision_engine_form') as session:
        auth_state = resolve_auth_state(request, session)
        service = TechnicalConsoleService(session)
        
        context = {
            'current_user': auth_state.current_user,
            'current_organization': auth_state.current_organization,
            'app_version': settings.APP_VERSION,
        }
        
        return templates.TemplateResponse(
            request=request, 
            name='admin/technical_console.html', 
            context=context
        )


@router.post('/technical/decision-engine/evaluate')
def evaluate_decision(
    request: Request,
    candidates: str = Form(''),
    criteria: str = Form(''),
):
    """Evaluate decision using GoT engine."""
    with managed_session(operation='technical.decision_evaluate') as session:
        auth_state = resolve_auth_state(request, session)
        service = TechnicalConsoleService(session)
        
        # Parse candidates and criteria from form data
        # This is a simplified implementation - real parsing would be more robust
        candidate_list = [c.strip() for c in candidates.split(',') if c.strip()]
        criteria_list = [c.strip() for c in criteria.split(',') if c.strip()]
        
        # Create candidate objects
        from app.services.technical_console.decision_engine import DecisionCandidate
        candidates_objects = [
            DecisionCandidate(
                id=f"candidate_{i}",
                name=candidate,
                data={"performance_score": 0.8, "cost_score": 0.7, "security_score": 0.9, "scalability_score": 0.6}
            )
            for i, candidate in enumerate(candidate_list)
        ]
        
        # Create criteria objects
        from app.services.technical_console.decision_engine import DecisionCriteria
        criteria_objects = [
            DecisionCriteria("performance", 0.3, "Performance and efficiency"),
            DecisionCriteria("cost", 0.25, "Cost effectiveness"),
            DecisionCriteria("security", 0.25, "Security and compliance"),
            DecisionCriteria("scalability", 0.2, "Scalability and growth potential")
        ]
        
        results = service.evaluate_technical_decision(candidates_objects, criteria_objects)
        
        return templates.TemplateResponse(
            request=request,
            name='admin/technical_console.html',
            context={
                'current_user': auth_state.current_user,
                'current_organization': auth_state.current_organization,
                'app_version': settings.APP_VERSION,
                'decision_results': results,
                'evaluated_candidates': candidate_list,
                'evaluated_criteria': criteria_list
            }
        )


