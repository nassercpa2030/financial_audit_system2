from __future__ import annotations

from fastapi import Form, Query, Request, status
from fastapi.responses import RedirectResponse


ADMIN_CLASSIFICATION_URL = "/admin/access-control?tab=classification"


def file_tab_settings_page(request: Request, file_id: int, acting_user_id: int | None = Query(default=None)):
    return RedirectResponse(url=ADMIN_CLASSIFICATION_URL, status_code=status.HTTP_303_SEE_OTHER)


def save_file_classification_path(
    request: Request,
    file_id: int,
    statement_name: str = Form(...),
    main_tab: str = Form(...),
    sub_tab: str = Form(...),
    detail_tab: str = Form(...),
    path_id: str = Form(""),
    acting_user_id: str = Form(""),
):
    return RedirectResponse(url=ADMIN_CLASSIFICATION_URL, status_code=status.HTTP_303_SEE_OTHER)


def toggle_file_classification_path(
    request: Request,
    file_id: int,
    path_id: int,
    is_active: str = Form("1"),
    acting_user_id: str = Form(""),
):
    return RedirectResponse(url=ADMIN_CLASSIFICATION_URL, status_code=status.HTTP_303_SEE_OTHER)
