from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from app.models.engagement_file import EngagementFile


class TBParserMappingMixin:
    def _suggest_column_mapping(self, headers: list[str]) -> dict[str, str]:
            return self._mapping_service.suggest_column_mapping(headers)


    def _build_mapping_preview_rows(
            self,
            *,
            rows: list[list[str]],
            mapping: dict[str, str],
            headers: list[str],
        ) -> list[dict[str, str]]:
            return self._mapping_service.build_mapping_preview_rows(rows=rows, mapping=mapping, headers=headers)
