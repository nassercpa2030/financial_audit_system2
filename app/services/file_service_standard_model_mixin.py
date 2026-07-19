from __future__ import annotations

from typing import Any

import pandas as pd

from app.models.engagement_file import EngagementFile


class FileServiceStandardModelMixin:
    def _build_standardized_model(
        self,
        *,
        engagement_file: EngagementFile,
        data_frame: pd.DataFrame,
        mapping: dict[str, str],
        headers: list[str],
        row_decisions: dict[str, str],
        account_tabs: dict[str, dict[str, str]],
    ) -> dict[str, Any]:
        return self.standardized_model_service._build_standardized_model(
            engagement_file=engagement_file,
            data_frame=data_frame,
            mapping=mapping,
            headers=headers,
            row_decisions=row_decisions,
            account_tabs=account_tabs,
        )
