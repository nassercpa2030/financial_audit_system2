"""
admin_routes — compatibility wrapper.
Actual implementation lives in app.api.admin sub-package.
"""
from app.api.admin import router
from app.api.admin.context import build_access_context, get_access_service, templates

__all__ = ["router", "build_access_context", "get_access_service", "templates"]
