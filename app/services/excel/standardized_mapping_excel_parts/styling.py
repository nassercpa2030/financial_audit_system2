from __future__ import annotations

from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.table import Table, TableStyleInfo


def _style_main_sheet(self, ws, total_row_index: int) -> None:
    header_fill = PatternFill("solid", fgColor="FFD966")
    total_fill = PatternFill("solid", fgColor="FFF2CC")
    border = Border(
        left=Side(style="thin", color="D9B300"),
        right=Side(style="thin", color="D9B300"),
        top=Side(style="thin", color="D9B300"),
        bottom=Side(style="thin", color="D9B300"),
    )
    header_font = Font(bold=True)
    total_font = Font(bold=True)
    center = Alignment(horizontal="center", vertical="center")
    right = Alignment(horizontal="right", vertical="center")
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = center
        cell.border = border
    for row in ws.iter_rows(min_row=2, max_row=total_row_index):
        for cell in row:
            cell.border = border
            cell.alignment = center if cell.column in {1, 2, 5, 6, 7, 8, 9, 10} else right
    for cell in ws[total_row_index]:
        cell.fill = total_fill
        cell.font = total_font
    widths = {
        "A": 8,
        "B": 18,
        "C": 34,
        "D": 14,
        "E": 14,
        "F": 14,
        "G": 14,
        "H": 14,
        "I": 14,
        "J": 18,
        "K": 18,
        "L": 18,
        "M": 18,
        "N": 16,
        "O": 14,
    }
    for col, width in widths.items():
        ws.column_dimensions[col].width = width
    ws.freeze_panes = "A2"
    table = Table(displayName="StandardizedMappingTable", ref=f"A1:O{total_row_index}")
    table.tableStyleInfo = TableStyleInfo(
        name="TableStyleMedium9",
        showFirstColumn=False,
        showLastColumn=False,
        showRowStripes=True,
        showColumnStripes=False,
    )
    ws.add_table(table)
