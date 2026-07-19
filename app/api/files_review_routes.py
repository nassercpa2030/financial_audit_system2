from __future__ import annotations

from fastapi import APIRouter

from app.api.files_config import FILES_PREFIX, FILES_TAGS
from app.api.file_routes_overview_parts.review import (
    add_review_scope_document,
    add_review_scope_note,
    reopen_file_for_preparation,
    save_review_materiality,
    toggle_review_scope_row,
    transition_file_to_review,
)

router = APIRouter(prefix=FILES_PREFIX, tags=FILES_TAGS)
router.add_api_route("/{file_id}/review/materiality", save_review_materiality, methods=["POST"])
router.add_api_route("/{file_id}/review/examination-scope/{row_uid}/toggle", toggle_review_scope_row, methods=["POST"])
router.add_api_route("/{file_id}/review/examination-scope/{row_uid}/notes", add_review_scope_note, methods=["POST"])
router.add_api_route("/{file_id}/review/examination-scope/{row_uid}/documents", add_review_scope_document, methods=["POST"])
router.add_api_route("/{file_id}/review/transition", transition_file_to_review, methods=["POST"])
router.add_api_route("/{file_id}/review/reopen-preparation", reopen_file_for_preparation, methods=["POST"])
