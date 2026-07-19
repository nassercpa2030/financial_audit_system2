from __future__ import annotations

from fastapi import APIRouter

from app.api.files_config import FILES_PREFIX, FILES_TAGS
from app.api.file_routes_trial_balance_actions import register_trial_balance_routes

router = APIRouter(prefix=FILES_PREFIX, tags=FILES_TAGS)
register_trial_balance_routes(router)
