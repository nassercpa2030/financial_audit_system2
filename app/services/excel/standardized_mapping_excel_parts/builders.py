from __future__ import annotations

from pathlib import Path
from typing import Any

from openpyxl import Workbook, load_workbook


def build_and_save_workbook(self, *, engagement_file, standard_model: dict[str, Any], output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    ws = wb.active
    ws.title = "الميزان المبوب"
    map_ws = wb.create_sheet("خريطة القوائم المنسدلة")

    headers = [*self.REQUIRED_HEADERS, "مصدر التبويب", "External ID"]
    ws.append(headers)

    rows = list(standard_model.get("rows") or [])
    numeric_total_indices = {4: 0, 5: 0, 6: 0, 7: 0, 8: 0, 9: 0}
    for seq, row in enumerate(rows, start=1):
        values = [
            seq,
            str(row.get("account_code") or "").strip(),
            str(row.get("account_name") or row.get("account_display") or "").strip(),
            int(round(float(row.get("opening_debit") or 0.0))),
            int(round(float(row.get("opening_credit") or 0.0))),
            int(round(float(row.get("period_debit") or 0.0))),
            int(round(float(row.get("period_credit") or 0.0))),
            int(round(float(row.get("closing_debit") or 0.0))),
            int(round(float(row.get("closing_credit") or 0.0))),
            str(row.get("statement_tab") or "").strip(),
            str(row.get("main_tab") or "").strip(),
            str(row.get("sub_tab") or "").strip(),
            str(row.get("detail_tab") or "").strip(),
            str(row.get("tab_source_display") or row.get("classification_origin_label") or "").strip(),
            str(row.get("external_id") or self._build_external_id(engagement_file.id, row.get("row_uid"))),
        ]
        ws.append(values)
        for idx in numeric_total_indices.keys():
            numeric_total_indices[idx] += int(values[idx - 1] or 0)

    total_row_index = len(rows) + 2
    ws.append([
        "",
        "",
        "إجمالي",
        numeric_total_indices[4],
        numeric_total_indices[5],
        numeric_total_indices[6],
        numeric_total_indices[7],
        numeric_total_indices[8],
        numeric_total_indices[9],
        "",
        "",
        "",
        "",
        "",
        "",
    ])

    self._style_main_sheet(ws, total_row_index)
    self._build_dropdown_map_sheet(map_ws)
    self._attach_dropdowns(ws, total_row_index)
    self._hide_metadata_columns(ws)

    wb.save(output_path)
    return output_path


def import_roundtrip_tabs(self, workbook_path: Path) -> list[dict[str, str]]:
    wb = load_workbook(workbook_path, data_only=True)
    ws = wb[wb.sheetnames[0]]
    headers = [str(cell.value or "").strip() for cell in ws[1]]
    header_index = {header: idx + 1 for idx, header in enumerate(headers)}

    def resolve_header(*aliases: str) -> int:
        for alias in aliases:
            idx = header_index.get(alias)
            if idx:
                return idx
        return 0

    external_idx = resolve_header("External ID", "ExternalID", "external_id")
    if not external_idx:
        raise ValueError("ملف Excel المرفوع لا يحتوي على عمود External ID المطلوب للتحديث.")

    statement_idx = resolve_header("تبويب قائمة", "القائمة", "Statement Tab")
    main_idx = resolve_header("تبويب مستوى اول", "التصنيف الرئيسي", "الرئيسي", "Main Tab")
    sub_idx = resolve_header("تبويب مستوى ثاني", "المستوى الثاني", "Sub Tab")
    detail_idx = resolve_header("تبويب مستوى ثالث", "المستوى الثالث", "Detail Tab")

    imported_rows: list[dict[str, str]] = []
    for row_idx in range(2, ws.max_row + 1):
        external_id = str(ws.cell(row_idx, external_idx).value or "").strip()
        if not external_id:
            continue
        imported_rows.append({
            "external_id": external_id,
            "statement_tab": str(ws.cell(row_idx, statement_idx).value or "").strip() if statement_idx else "",
            "main_tab": str(ws.cell(row_idx, main_idx).value or "").strip() if main_idx else "",
            "sub_tab": str(ws.cell(row_idx, sub_idx).value or "").strip() if sub_idx else "",
            "detail_tab": str(ws.cell(row_idx, detail_idx).value or "").strip() if detail_idx else "",
        })
    return imported_rows
