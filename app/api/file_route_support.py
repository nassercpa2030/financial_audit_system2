from __future__ import annotations

from contextlib import contextmanager
from importlib import import_module

from app.core.database import SessionLocal
from app.core.runtime_safety import managed_service
from app.repositories.engagement_file_repository import EngagementFileRepository
from app.services.file_service import FileService
from app.ui.file_navigation import build_file_subpage_url, subpage_key_from_state


def get_file_service() -> FileService:
    session = SessionLocal()
    repository = EngagementFileRepository(session)
    return FileService(repository)


@contextmanager
def file_service_scope(*, operation: str):
    compat_module = import_module('app.api.files_runtime')
    service_factory = getattr(compat_module, 'get_file_service', get_file_service)
    with managed_service(service_factory, operation=operation) as service:
        yield service


def build_redirect_to_subpage(
    file_obj,
    *,
    section: str,
    sheet_name: str | None = None,
    header_row_number: int | None = None,
    initial_tab: str = "columns",
    standardized_tab: str = "accounts",
) -> str:
    subpage = subpage_key_from_state(section, initial_tab, standardized_tab)
    effective_header_row = header_row_number
    if effective_header_row is None and getattr(file_obj, 'trial_balance_header_row_index', None) is not None:
        effective_header_row = int(file_obj.trial_balance_header_row_index) + 1
    return build_file_subpage_url(
        file_obj.id,
        subpage,
        sheet_name=sheet_name or getattr(file_obj, 'trial_balance_selected_sheet', None),
        header_row_number=effective_header_row,
        initial_tab=initial_tab,
        standardized_tab=standardized_tab,
    )
