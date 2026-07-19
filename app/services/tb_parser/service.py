from __future__ import annotations

from typing import Any, Callable

from app.services.mapping_service import MappingService
from .mapping import TBParserMappingMixin
from .preview import TBParserPreviewMixin
from .utils import TBParserUtilsMixin


class TBParserService(TBParserPreviewMixin, TBParserMappingMixin, TBParserUtilsMixin):
    def __init__(
        self,
        *,
        standardized_model_builder: Callable[..., dict[str, Any]],
        load_mapping: Callable[[str | None], dict[str, str]],
        load_account_tabs: Callable[[str | None], dict[str, dict[str, str]]],
        get_mapping_fields: Callable[[], list[dict[str, Any]]],
        mapping_service: MappingService | None = None,
    ) -> None:
        self._standardized_model_builder = standardized_model_builder
        self._load_mapping = load_mapping
        self._load_account_tabs = load_account_tabs
        self._get_mapping_fields = get_mapping_fields
        self._mapping_service = mapping_service or MappingService()
