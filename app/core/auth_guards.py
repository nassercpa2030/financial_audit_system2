from __future__ import annotations

from fastapi import HTTPException, status
from fastapi.responses import RedirectResponse


def login_redirect_response(next_url: str) -> RedirectResponse:
    safe_next = next_url if next_url.startswith('/') else '/files/'
    return RedirectResponse(url=f'/auth/login?next={safe_next}', status_code=status.HTTP_303_SEE_OTHER)


def ensure_authenticated(current_user, *, next_url: str):
    if current_user is None:
        return login_redirect_response(next_url)
    return None


def ensure_admin(current_user):
    if current_user is None:
        raise HTTPException(status_code=401, detail='يلزم تسجيل الدخول أولاً.')
    if getattr(getattr(current_user, 'role', None), 'code', '') != 'system_admin':
        raise HTTPException(status_code=403, detail='هذه الصفحة متاحة لمسؤول النظام فقط.')
