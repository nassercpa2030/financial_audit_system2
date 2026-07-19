from __future__ import annotations

from ..base import StatementFormattingMixin
from .service_parts import IncomeStatementBuildMixin, IncomeStatementCollectionMixin, IncomeStatementRowMixin


class IncomeStatementIFRS18Builder(
    IncomeStatementBuildMixin,
    IncomeStatementCollectionMixin,
    IncomeStatementRowMixin,
    StatementFormattingMixin,
):
    pass
