from __future__ import annotations

from fastapi import APIRouter, Form, Request, status
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from app.core.runtime_safety import managed_session
from app.core.session_auth import resolve_auth_state, set_session_user_id
from app.core.security_middleware import generate_csrf_token
from app.repositories.access_control_repository import AccessControlRepository
from app.services.security import AuthService

router = APIRouter(prefix='/auth', tags=['auth'])
templates = Jinja2Templates(directory='templates')


def _safe_redirect(target: str | None, *, fallback: str = '/files/') -> str:
    text = str(target or '').strip()
    return text if text.startswith('/') else fallback


@router.get('/login')
def login_form(request: Request, next: str = '/files/', error: str = ''):
    with managed_session(operation='auth.login_form') as session:
        auth_state = resolve_auth_state(request, session)
        if auth_state.current_user is not None:
            return RedirectResponse(url=_safe_redirect(next), status_code=status.HTTP_303_SEE_OTHER)
        
        # Generate CSRF token for login form
        csrf_token = generate_csrf_token()
        request.session['csrf_token'] = csrf_token
        
        return templates.TemplateResponse(
            request=request,
            name='auth/login.html',
            context={
                'next_url': _safe_redirect(next),
                'error_message': error,
                'current_user': auth_state.current_user,
                'acting_user_id': auth_state.acting_user_id,
                'current_organization': auth_state.current_organization,
                'csrf_token': csrf_token,
            },
        )


@router.post('/login')
def login_submit(
    request: Request,
    username: str = Form(''),
    password: str = Form(''),
    redirect_to: str = Form('/files/'),
):
    with managed_session(operation='auth.login_submit') as session:
        repository = AccessControlRepository(session)
        service = AuthService(repository)
        user = service.authenticate(username=username, password=password)
        if user is None:
            return templates.TemplateResponse(
                request=request,
                name='auth/login.html',
                context={
                    'next_url': _safe_redirect(redirect_to),
                    'error_message': 'اسم المستخدم أو كلمة المرور غير صحيحين.',
                    'submitted_username': username,
                    'current_user': None,
                    'acting_user_id': None,
                    'current_organization': None,
                },
                status_code=status.HTTP_401_UNAUTHORIZED,
            )
        set_session_user_id(request, user.id)
        return RedirectResponse(url=_safe_redirect(redirect_to), status_code=status.HTTP_303_SEE_OTHER)


@router.post('/acting-user')
def set_acting_user(
    request: Request,
    acting_user_id: str = Form(''),
    redirect_to: str = Form('/files/'),
):
    with managed_session(operation='auth.set_acting_user') as session:
        auth_state = resolve_auth_state(request, session)
        if auth_state.current_user is None or getattr(getattr(auth_state.current_user, 'role', None), 'code', '') != 'system_admin':
            return RedirectResponse(url='/auth/login?next=/files/', status_code=status.HTTP_303_SEE_OTHER)
        cleaned = acting_user_id.strip()
        safe_redirect = _safe_redirect(redirect_to)
        if not cleaned:
            return RedirectResponse(url=safe_redirect, status_code=status.HTTP_303_SEE_OTHER)
        return RedirectResponse(url=f"{safe_redirect}{'&' if '?' in safe_redirect else '?'}acting_user_id={cleaned}", status_code=status.HTTP_303_SEE_OTHER)


@router.post('/logout')
def clear_acting_user(request: Request, redirect_to: str = Form('/auth/login')):
    set_session_user_id(request, None)
    safe_redirect = _safe_redirect(redirect_to, fallback='/auth/login')
    return RedirectResponse(url=safe_redirect, status_code=status.HTTP_303_SEE_OTHER)
