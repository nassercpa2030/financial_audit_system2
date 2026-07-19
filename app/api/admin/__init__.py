"""admin routes sub-package — split from monolithic admin_routes.py."""
from __future__ import annotations

from fastapi import APIRouter

from .user_routes import router as user_router
from .team_routes import router as team_router
from .classification_routes import router as classification_router
from .permission_routes import router as permission_router

router = APIRouter(prefix='/admin', tags=['admin'])
router.include_router(user_router)
router.include_router(team_router)
router.include_router(classification_router)
router.include_router(permission_router)

__all__ = ["router"]
