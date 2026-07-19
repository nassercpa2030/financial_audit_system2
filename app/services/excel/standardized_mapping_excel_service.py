from __future__ import annotations

from app.services.excel.standardized_mapping_excel_parts.builders import build_and_save_workbook, import_roundtrip_tabs
from app.services.excel.standardized_mapping_excel_parts.dropdowns import (
    _attach_dropdowns,
    _build_dropdown_map_sheet,
    _hide_metadata_columns,
)
from app.services.excel.standardized_mapping_excel_parts.styling import _style_main_sheet


class StandardizedMappingExcelService:
    REQUIRED_HEADERS = [
        "مسلسل",
        "رقم الحساب",
        "اسم الحساب",
        "مدين افتتاحي",
        "دائن افتتاحي",
        "مدين حركات",
        "دائن حركات",
        "مدين ختامي",
        "دائن ختامي",
        "تبويب قائمة",
        "تبويب مستوى اول",
        "تبويب مستوى ثاني",
        "تبويب مستوى ثالث",
    ]

    def __init__(self, file_service) -> None:
        self.file_service = file_service

    build_and_save_workbook = build_and_save_workbook
    import_roundtrip_tabs = import_roundtrip_tabs
    _style_main_sheet = _style_main_sheet
    _build_dropdown_map_sheet = _build_dropdown_map_sheet
    _attach_dropdowns = _attach_dropdowns
    _hide_metadata_columns = _hide_metadata_columns

    @staticmethod
    def _build_external_id(file_id: int, row_uid: str | None) -> str:
        return f"TBMAP-{file_id}-{str(row_uid or '').strip()}"
