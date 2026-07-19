from __future__ import annotations

from fastapi import APIRouter

from app.api.files_config import FILES_PREFIX, FILES_TAGS
from app.api.file_routes_overview_parts.root_and_creation import (
    create_file,
    file_detail_redirect,
    list_files,
    new_file_form,
)

router = APIRouter(prefix=FILES_PREFIX, tags=FILES_TAGS)
router.add_api_route("", list_files, methods=["GET"])
router.add_api_route("/new", new_file_form, methods=["GET"])
router.add_api_route("", create_file, methods=["POST"])
router.add_api_route("/{file_id}", file_detail_redirect, methods=["GET"])
