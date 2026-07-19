from __future__ import annotations

import time
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware

from app.api.admin_routes import router as admin_router
from app.api.auth_routes import router as auth_router
from app.api.client_routes import router as client_router
from app.api.files_router import router as file_router
from app.api.health_routes import router as health_router
from app.api.technical_routes import router as technical_router
from app.core.database import initialize_database
from app.core.database_schema_guard import require_schema_compatibility
from app.core.runtime_safety import configure_app_logging, get_runtime_logger, managed_session, request_log_message
from app.core.session_auth import resolve_auth_state
from app.core.settings import settings
from app.core.security_middleware import BasicRateLimitMiddleware, CSRFProtectionMiddleware, AdvancedRateLimitMiddleware

configure_app_logging()
logger = get_runtime_logger('financial_draft.http')

app = FastAPI(title=settings.APP_NAME)


@app.on_event("startup")
def startup_event():
    """Ensure database schema is compatible before starting the application."""
    require_schema_compatibility()
app.add_middleware(SessionMiddleware, secret_key=settings.SESSION_SECRET_KEY)
# Add CSRF protection for state-changing operations
app.add_middleware(CSRFProtectionMiddleware)
# Add advanced rate limiting for multiple endpoints
app.add_middleware(AdvancedRateLimitMiddleware)
app.mount('/static', StaticFiles(directory='static'), name='static')
templates = Jinja2Templates(directory='templates')


def _append_query_value(url: str, **params: str) -> str:
    parts = urlsplit(url)
    query = dict(parse_qsl(parts.query, keep_blank_values=True))
    query.update({k: v for k, v in params.items() if v is not None})
    return urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(query, doseq=True), parts.fragment))


def _is_html_conflict_request(request: Request) -> bool:
    accept = (request.headers.get('accept') or '').lower()
    content_type = (request.headers.get('content-type') or '').lower()
    return request.method.upper() == 'POST' and request.url.path.startswith('/files/') and ('text/html' in accept or 'application/x-www-form-urlencoded' in content_type or 'multipart/form-data' in content_type)

app.include_router(file_router)
app.include_router(admin_router)
app.include_router(auth_router)
app.include_router(client_router)
app.include_router(health_router)
app.include_router(technical_router)


@app.middleware('http')
async def log_http_requests(request: Request, call_next):
    started = time.perf_counter()
    response = await call_next(request)
    duration_ms = (time.perf_counter() - started) * 1000
    logger.info(request_log_message(request.method, request.url.path, response.status_code, duration_ms))
    return response




@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    if exc.status_code == 409 and _is_html_conflict_request(request):
        referer = request.headers.get('referer') or str(request.url.replace(query=''))
        target = _append_query_value(referer, conflict_message=str(exc.detail or 'تم تعديل الملف من مكان آخر. حدّث الصفحة ثم أعد المحاولة.'))
        return RedirectResponse(url=target, status_code=303)
    return JSONResponse(status_code=exc.status_code, content={'detail': exc.detail})


@app.on_event('startup')
def on_startup() -> None:
    initialize_database()


@app.get('/')
def home(request: Request):
    with managed_session(operation='home.page') as session:
        auth_state = resolve_auth_state(request, session)
        return templates.TemplateResponse(
            request=request,
            name='base/home.html',
            context={
                'app_name': settings.APP_NAME,
                'app_version': settings.APP_VERSION,
                'app_phase_title': settings.APP_PHASE_TITLE,
                'app_phase_summary': settings.APP_PHASE_SUMMARY,
                'app_next_step': settings.APP_NEXT_STEP,
                'environment': settings.APP_ENV,
                'current_user': auth_state.current_user,
                'acting_user_id': auth_state.acting_user_id,
                'current_organization': auth_state.current_organization,
            },
        )
