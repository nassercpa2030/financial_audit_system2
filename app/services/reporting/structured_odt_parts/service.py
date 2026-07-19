from __future__ import annotations

from .base import ODTBaseMixin
from .renderers import ODTRenderMixin
from .templates import ODTTemplateMixin


class ODTExportService(ODTBaseMixin, ODTRenderMixin, ODTTemplateMixin):
    TEMPLATE_CODE = "financial_statements_ar_basic"
    TEMPLATE_TITLE = "قالب ODT عربي أساسي للقوائم المالية"
    TEMPLATE_DESCRIPTION = "قالب تأسيسي يربط القوائم والإيضاحات الناتجة من النظام داخل ملف ODT جاهز للمراجعة والطباعة الأولية."
    BLOCK_MARKERS = {
        "cover": "<!--BLOCK:COVER-->",
        "balance_sheet": "<!--BLOCK:BALANCE_SHEET-->",
        "income_statement": "<!--BLOCK:INCOME_STATEMENT-->",
        "equity_statement": "<!--BLOCK:EQUITY_STATEMENT-->",
        "cash_flow": "<!--BLOCK:CASH_FLOW-->",
        "profit_tab": "<!--BLOCK:PROFIT_TAB-->",
        "adjusted_profit": "<!--BLOCK:ADJUSTED_PROFIT-->",
        "zakat_bridge": "<!--BLOCK:ZAKAT_BRIDGE-->",
        "financial_position_notes": "<!--BLOCK:FINANCIAL_POSITION_NOTES-->",
        "income_statement_notes": "<!--BLOCK:INCOME_STATEMENT_NOTES-->",
        "export_meta": "<!--BLOCK:EXPORT_META-->",
    }
