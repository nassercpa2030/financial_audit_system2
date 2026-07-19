from __future__ import annotations

from .recalculation import BalanceSheetRecalculationMixin


class BalanceSheetScenarioSummaryMixin(BalanceSheetRecalculationMixin):
    def _build_summary(self, sections: list[dict]) -> dict:
        assets_opening_raw = next((self.to_float(section.get("opening_total_value")) for section in sections if section.get("title") == "الأصول"), 0.0)
        liabilities_opening_raw = next((self.to_float(section.get("opening_total_value")) for section in sections if section.get("title") == "الخصوم"), 0.0)
        equity_opening_raw = next((self.to_float(section.get("opening_total_value")) for section in sections if section.get("title") == "حقوق الملكية"), 0.0)
        assets_closing_raw = next((self.to_float(section.get("closing_total_value")) for section in sections if section.get("title") == "الأصول"), 0.0)
        liabilities_closing_raw = next((self.to_float(section.get("closing_total_value")) for section in sections if section.get("title") == "الخصوم"), 0.0)
        equity_closing_raw = next((self.to_float(section.get("closing_total_value")) for section in sections if section.get("title") == "حقوق الملكية"), 0.0)

        assets_opening = abs(assets_opening_raw)
        liabilities_opening = abs(liabilities_opening_raw)
        equity_opening = equity_opening_raw
        liabilities_and_equity_opening = liabilities_opening + equity_opening
        opening_equation_difference = assets_opening - liabilities_and_equity_opening

        assets_closing = abs(assets_closing_raw)
        liabilities_closing = abs(liabilities_closing_raw)
        equity_closing = equity_closing_raw
        liabilities_and_equity_closing = liabilities_closing + equity_closing
        closing_equation_difference = assets_closing - liabilities_and_equity_closing

        return {
            "assets_total": self.format_amount(assets_closing),
            "liabilities_total": self.format_amount(liabilities_closing),
            "equity_total": self.format_amount_for_section(equity_closing, signed=True),
            "liabilities_and_equity_total": self.format_amount_for_section(liabilities_and_equity_closing, signed=True),
            "equation_difference": self.format_signed_amount(closing_equation_difference),
            "equation_status": "متوازن" if abs(closing_equation_difference) < 1e-9 else "غير متوازن",
            "opening_assets_total": self.format_amount(assets_opening),
            "opening_liabilities_total": self.format_amount(liabilities_opening),
            "opening_equity_total": self.format_amount_for_section(equity_opening, signed=True),
            "opening_liabilities_and_equity_total": self.format_amount_for_section(liabilities_and_equity_opening, signed=True),
            "opening_equation_difference": self.format_signed_amount(opening_equation_difference),
            "opening_equation_status": "متوازن" if abs(opening_equation_difference) < 1e-9 else "غير متوازن",
            "assets_total_value": assets_closing,
            "liabilities_total_value": liabilities_closing,
            "equity_total_value": equity_closing,
            "liabilities_and_equity_total_value": liabilities_and_equity_closing,
            "equation_difference_value": closing_equation_difference,
            "opening_assets_total_value": assets_opening,
            "opening_liabilities_total_value": liabilities_opening,
            "opening_equity_total_value": equity_opening,
            "opening_liabilities_and_equity_total_value": liabilities_and_equity_opening,
            "opening_equation_difference_value": opening_equation_difference,
        }
