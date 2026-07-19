"""file_adjustments routes sub-package — split from monolithic file_routes_adjustments.py."""
from __future__ import annotations

from fastapi import APIRouter

from .page_routes import router as page_router
from .action_routes import router as action_router
from .download_routes import router as download_router

router = APIRouter(prefix="/files", tags=["file-adjustments"])
router.include_router(page_router)
router.include_router(action_router)
router.include_router(download_router)

__all__ = ["router"]
