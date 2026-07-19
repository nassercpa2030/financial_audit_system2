from __future__ import annotations

from typing import Any

from dateutil.relativedelta import relativedelta

from .balance_sheet_builder import BalanceSheetBuilder
from .cash_flow_builder import CashFlowBuilder
from .disclosures import GeneralDisclosuresBuilder, SupplementaryDisclosuresBuilder
from .equity_statement_builder import EquityStatementBuilder
from .fixed_assets_note_builder import FixedAssetsNoteBuilder
from .income_statement_ifrs18_builder import IncomeStatementIFRS18Builder
from .income.profit_tabs import MPMDisclosureBuilder, ProfitTabBuilder
from .linking import StatementLinkingService
from .cross_checks import StatementCrossCheckService
from .note_mapping_registry import STATEMENT_NOTE_NETWORK
from .notes_builder import NotesBuilder
from .validation import FinancialStatementsValidator
from .zakat.adjusted_profit_builder import AdjustedProfitBuilder
from .zakat.base_builder import ZakatBaseBuilder
from .zakat_note_builder import ZakatNoteBuilder


class StatementsWorkspaceBuilder:
    def __init__(self) -> None:
        self.notes_builder = NotesBuilder()
        self.general_disclosures_builder = GeneralDisclosuresBuilder()
        self.supplementary_disclosures_builder = SupplementaryDisclosuresBuilder()
        self.balance_sheet_builder = BalanceSheetBuilder()
        self.income_statement_builder = IncomeStatementIFRS18Builder()
        self.profit_tab_builder = ProfitTabBuilder()
        self.adjusted_profit_builder = AdjustedProfitBuilder()
        self.equity_statement_builder = EquityStatementBuilder()
        self.cash_flow_builder = CashFlowBuilder()
        self.fixed_assets_builder = FixedAssetsNoteBuilder()
        self.zakat_base_builder = ZakatBaseBuilder()
        self.zakat_builder = ZakatNoteBuilder()
        self.mpm_builder = MPMDisclosureBuilder()
        self.validator = FinancialStatementsValidator()
        self.linking_service = StatementLinkingService()
        self.cross_check_service = StatementCrossCheckService()

    def build(self, engagement_file, standard_model: dict[str, Any] | None) -> dict[str, Any]:
        period_end = getattr(engagement_file, "period_end", None)
        opening_date = (period_end - relativedelta(years=1)) if period_end else None
        show_comparative = bool(getattr(engagement_file, 'show_comparative_columns', False))
        notes_payload = self.notes_builder.build(
            standard_model,
            fiscal_year_label=period_end.strftime("%d/%m/%Y") if period_end else getattr(engagement_file, "fiscal_year_label", "") or "",
            comparative_label=opening_date.strftime("%d/%m/%Y") if opening_date else "مقارن",
            show_comparative=show_comparative,
        )
        general_disclosures = self.general_disclosures_builder.build(engagement_file, standard_model, notes_payload)
        income_statement = self.income_statement_builder.build(engagement_file, standard_model, notes_payload)
        profit_tab = self.profit_tab_builder.build(income_statement)
        adjusted_profit = self.adjusted_profit_builder.build(standard_model, income_statement)
        balance_sheet = self.balance_sheet_builder.build(
            standard_model,
            notes_payload,
            income_statement,
            retained_method=getattr(engagement_file, "retained_earnings_method", "after_zakat_direct") or "after_zakat_direct",
        )
        equity_statement = self.equity_statement_builder.build(standard_model, balance_sheet, income_statement)
        zakat_base = self.zakat_base_builder.build(engagement_file, standard_model, adjusted_profit, equity_statement)
        cash_flow = self.cash_flow_builder.build(standard_model, notes_payload, income_statement)
        fixed_assets = self.fixed_assets_builder.build(standard_model, notes_payload)
        zakat = self.zakat_builder.build(engagement_file, notes_payload, adjusted_profit, zakat_base)
        supplementary_disclosures = self.supplementary_disclosures_builder.build(engagement_file, standard_model, zakat, notes_payload)
        mpm_disclosure = self.mpm_builder.build(standard_model, income_statement)
        statement_linkage = self.linking_service.build(
            notes_payload=notes_payload,
            balance_sheet=balance_sheet,
            income_statement=income_statement,
        )
        cross_checks = self.cross_check_service.build(
            income_statement=income_statement,
            balance_sheet=balance_sheet,
            equity_statement=equity_statement,
            cash_flow=cash_flow,
            notes_payload=notes_payload,
            zakat=zakat,
            zakat_base=zakat_base,
        )
        validation = self.validator.validate(
            balance_sheet=balance_sheet,
            income_statement=income_statement,
            equity_statement=equity_statement,
            cash_flow=cash_flow,
            notes_payload=notes_payload,
            fixed_assets=fixed_assets,
            zakat=zakat,
            general_disclosures=general_disclosures,
            supplementary_disclosures=supplementary_disclosures,
            statement_linkage=statement_linkage,
            cross_checks=cross_checks,
        )
        completeness = {
            "general_disclosures": general_disclosures.get("summary", {}).get("count", 0),
            "supplementary_disclosures": supplementary_disclosures.get("summary", {}).get("count", 0),
            "financial_position_notes": sum(1 for note in notes_payload.get("financial_position", []) if note.get("has_rows")),
            "income_statement_notes": sum(1 for note in notes_payload.get("income_statement", []) if note.get("has_rows")),
            "total_note_groups": sum(len([group for group in note.get("groups", []) if group.get("has_rows")]) for note in [*notes_payload.get("financial_position", []), *notes_payload.get("income_statement", [])]),
            "validation_status": validation.get("status") or "unknown",
            "linked_notes_matched": statement_linkage.get("summary", {}).get("matched_count", 0),
            "linked_notes_mismatch": statement_linkage.get("summary", {}).get("mismatch_count", 0),
            "linked_notes_missing": statement_linkage.get("summary", {}).get("missing_link_count", 0),
            "cross_checks_total": cross_checks.get("summary", {}).get("total_checks", 0),
            "cross_checks_failed": cross_checks.get("summary", {}).get("failed_count", 0),
            "cross_checks_warning": cross_checks.get("summary", {}).get("warning_count", 0),
            "cross_checks_missing": cross_checks.get("summary", {}).get("missing_count", 0),
        }
        return {
            "available": bool(standard_model and standard_model.get("available")),
            "notes_payload": notes_payload,
            "general_disclosures": general_disclosures,
            "supplementary_disclosures": supplementary_disclosures,
            "statement_linkage": statement_linkage,
            "cross_checks": cross_checks,
            "validation": validation,
            "balance_sheet": balance_sheet,
            "income_statement": income_statement,
            "profit_tab": profit_tab,
            "adjusted_profit": adjusted_profit,
            "equity_statement": equity_statement,
            "cash_flow": cash_flow,
            "fixed_assets": fixed_assets,
            "zakat": zakat,
            "zakat_base": zakat_base,
            "mpm_disclosure": mpm_disclosure,
            "statement_note_network": STATEMENT_NOTE_NETWORK,
            "completeness": completeness,
        }
