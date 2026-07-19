from __future__ import annotations

from fastapi import APIRouter

from app.api.file_adjustments import router as adjustments_router
from app.api.files_root_routes import router as root_router
from app.api.files_review_routes import router as review_router
from app.api.report_library_routes import router as report_library_router
from app.api.files_settings_routes import router as settings_router
from app.api.files_statements_routes import router as statements_router
from app.api.files_trial_balance_routes import router as trial_balance_router
from app.api.files_workspace_page_routes import router as workspace_router

router = APIRouter()
router.include_router(trial_balance_router)
router.include_router(adjustments_router)
router.include_router(statements_router)
router.include_router(root_router)
router.include_router(workspace_router)
router.include_router(review_router)
router.include_router(report_library_router)
router.include_router(settings_router)
