from __future__ import annotations

from fastapi import APIRouter, Query, Request

from app.api.files_config import FILES_PREFIX
from app.api.files_runtime import file_service_scope, render_file_workspace, resolve_current_user

router = APIRouter(prefix=FILES_PREFIX, tags=["files-statements"])


def _render_statements_page(request: Request, file_id: int, *, active_subpage: str, acting_user_id: int | None = None):
    with file_service_scope(operation=f'files.statements.{active_subpage}') as service:
        current_user, effective_acting_user_id = resolve_current_user(request, service.repository.session, acting_user_id)
        return render_file_workspace(
            request,
            service,
            file_id=file_id,
            active_section="statements",
            current_user=current_user,
            effective_acting_user_id=effective_acting_user_id,
            active_subpage_override=active_subpage,
        )


@router.get("/{file_id}/statements/balance-sheet")
def file_balance_sheet_page(request: Request, file_id: int, acting_user_id: int | None = Query(default=None)):
    return _render_statements_page(request, file_id, active_subpage="balance-sheet", acting_user_id=acting_user_id)


@router.get("/{file_id}/statements/income-statement")
def file_income_statement_page(request: Request, file_id: int, acting_user_id: int | None = Query(default=None)):
    return _render_statements_page(request, file_id, active_subpage="income-statement", acting_user_id=acting_user_id)


@router.get("/{file_id}/statements/cash-flow")
def file_cash_flow_page(request: Request, file_id: int, acting_user_id: int | None = Query(default=None)):
    return _render_statements_page(request, file_id, active_subpage="cash-flow", acting_user_id=acting_user_id)


@router.get("/{file_id}/statements/equity")
def file_equity_statement_page(request: Request, file_id: int, acting_user_id: int | None = Query(default=None)):
    return _render_statements_page(request, file_id, active_subpage="equity-statement", acting_user_id=acting_user_id)


@router.get("/{file_id}/notes/financial-position")
def file_financial_position_notes_page(request: Request, file_id: int, acting_user_id: int | None = Query(default=None)):
    return _render_statements_page(request, file_id, active_subpage="financial-position-notes", acting_user_id=acting_user_id)


@router.get("/{file_id}/notes/income-statement")
def file_income_statement_notes_page(request: Request, file_id: int, acting_user_id: int | None = Query(default=None)):
    return _render_statements_page(request, file_id, active_subpage="income-statement-notes", acting_user_id=acting_user_id)


@router.get("/{file_id}/notes/fixed-assets")
def file_fixed_assets_note_page(request: Request, file_id: int, acting_user_id: int | None = Query(default=None)):
    return _render_statements_page(request, file_id, active_subpage="fixed-assets-note", acting_user_id=acting_user_id)


@router.get("/{file_id}/notes/zakat")
def file_zakat_note_page(request: Request, file_id: int, acting_user_id: int | None = Query(default=None)):
    return _render_statements_page(request, file_id, active_subpage="zakat-note", acting_user_id=acting_user_id)


@router.get("/{file_id}/statements/profit")
def file_profit_tab_page(request: Request, file_id: int, acting_user_id: int | None = Query(default=None)):
    return _render_statements_page(request, file_id, active_subpage="profit-tab", acting_user_id=acting_user_id)


@router.get("/{file_id}/statements/adjusted-profit")
def file_adjusted_profit_page(request: Request, file_id: int, acting_user_id: int | None = Query(default=None)):
    return _render_statements_page(request, file_id, active_subpage="adjusted-profit", acting_user_id=acting_user_id)
