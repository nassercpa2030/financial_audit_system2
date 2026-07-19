from __future__ import annotations

from html import escape
from pathlib import Path
from typing import TYPE_CHECKING

from openpyxl import Workbook
from weasyprint import CSS, HTML

from app.core.settings import settings
from app.core.storage_paths import make_upload_relative

if TYPE_CHECKING:
    from app.models.engagement_file import EngagementFile


class WorkingAdjustmentExportsMixin:
    def _font_face_rules(self) -> str:
        fonts_dir = Path(settings.PROJECT_ROOT) / "static" / "fonts" / "pdf"
        configured_fonts = [
            ("PDFTitleArabic", "Amiri-Regular.ttf"),
            ("PDFTitleArabicBold", "Amiri-Bold.ttf"),
            ("PDFBodyArabic", "NotoNaskhArabic-Regular.ttf"),
            ("PDFBodyArabicBold", "NotoNaskhArabic-Bold.ttf"),
        ]
        rules: list[str] = []
        for family, filename in configured_fonts:
            font_path = fonts_dir / filename
            if not font_path.exists():
                continue
            uri = font_path.resolve().as_uri()
            rules.append(f"@font-face {{ font-family: '{family}'; src: url('{uri}'); }}")
        return "\n".join(rules)

    def _build_pdf_css(self) -> str:
        font_faces = self._font_face_rules()
        title_stack = "'PDFTitleArabicBold', 'PDFTitleArabic', 'Amiri', 'Noto Naskh Arabic', 'Arial', 'Tahoma', sans-serif"
        body_stack = "'PDFBodyArabic', 'Noto Naskh Arabic', 'Segoe UI', 'Tahoma', 'Arial', sans-serif"
        return f"""
            {font_faces}
            body {{ font-family: {body_stack}; direction: rtl; font-size: 12px; color: #0f172a; }}
            h1, h2, h3, th {{ font-family: {title_stack}; }}
            h1 {{ font-size: 20px; margin: 0 0 10px; }}
            .meta, .lines {{ width: 100%; border-collapse: collapse; margin-bottom: 14px; }}
            .meta th, .meta td, .lines th, .lines td {{ border: 1px solid #cbd5e1; padding: 8px; text-align: right; }}
            .meta th {{ background: #f8fafc; width: 22%; }}
            .lines th {{ background: #0f172a; color: white; }}
            .total td {{ background: #f8fafc; font-weight: 700; }}
            .muted {{ color: #475569; margin-bottom: 10px; }}
        """

    def _build_entry_artifacts(self, engagement_file: EngagementFile, entry: dict[str, object]) -> tuple[str, str]:
        entry_root = Path(settings.UPLOADS_DIR) / "journal_entries" / f"file_{engagement_file.id}"
        entry_root.mkdir(parents=True, exist_ok=True)
        safe_id = str(entry.get("entry_id") or "entry").replace("/", "-")
        pdf_path = entry_root / f"{safe_id}.pdf"
        xlsx_path = entry_root / f"{safe_id}.xlsx"
        self._build_pdf(pdf_path, engagement_file, entry)
        self._build_xlsx(xlsx_path, engagement_file, entry)
        return make_upload_relative(pdf_path), make_upload_relative(xlsx_path)

    def _build_pdf(self, output_path: Path, engagement_file: EngagementFile, entry: dict[str, object]) -> None:
        meta_rows = [
            ("رقم القيد", str(entry.get("entry_id") or "")),
            ("العميل", str(engagement_file.client_name or "")),
            ("الفترة", str(engagement_file.fiscal_year_label or "")),
            ("التاريخ", str(entry.get("entry_date") or "")),
            ("الحالة", str(entry.get("status") or "")),
            ("طبقة الأثر", str(entry.get("balance_layer_label") or self._layer_label(entry.get("balance_layer")))),
            ("البيان", str(entry.get("description") or "")),
        ]
        meta_html = "".join(f"<tr><th>{escape(label)}</th><td>{escape(value)}</td></tr>" for label, value in meta_rows)
        lines_html = []
        total_debit = 0.0
        total_credit = 0.0
        for line in self._iter_export_lines(entry):
            debit = float(line.get("debit") or 0.0)
            credit = float(line.get("credit") or 0.0)
            total_debit += debit
            total_credit += credit
            lines_html.append(
                f"<tr><td>{escape(str(line.get('account_code') or ''))}</td><td>{escape(str(line.get('account_name') or ''))}</td><td>{escape(str(line.get('description') or ''))}</td><td>{escape(f'{debit:g}' if debit else '')}</td><td>{escape(f'{credit:g}' if credit else '')}</td></tr>"
            )
        lines_html.append(f"<tr class='total'><td></td><td></td><td>الإجمالي</td><td>{escape(f'{total_debit:g}')}</td><td>{escape(f'{total_credit:g}')}</td></tr>")
        html = f"""
        <html lang='ar' dir='rtl'>
          <head>
            <meta charset='utf-8'>
            <style>
              {self._build_pdf_css()}
            </style>
          </head>
          <body>
            <h1>قيد عمل داخلي — {escape(str(entry.get('title') or 'قيد تسوية'))}</h1>
            <div class='muted'>نسخة عمل للمراجع داخل الملف</div>
            <table class='meta'>{meta_html}</table>
            <table class='lines'>
              <thead><tr><th>رقم الحساب</th><th>اسم الحساب</th><th>البيان</th><th>مدين</th><th>دائن</th></tr></thead>
              <tbody>{''.join(lines_html)}</tbody>
            </table>
          </body>
        </html>
        """
        # Create PDF with compatible WeasyPrint version
        from weasyprint import HTML, CSS
        try:
            HTML(string=html, base_url=str(output_path.parent)).write_pdf(str(output_path), stylesheets=[CSS(string='@page { size: A4; margin: 12mm; }')])
        except TypeError as e:
            # Handle newer WeasyPrint versions that have different PDF API
            if "PDF.__init__()" in str(e):
                # Use alternative approach for newer versions
                document = HTML(string=html, base_url=str(output_path.parent))
                document.write_pdf(str(output_path), stylesheets=[CSS(string='@page { size: A4; margin: 12mm; }')])
            else:
                raise

    def _build_xlsx(self, output_path: Path, engagement_file: EngagementFile, entry: dict[str, object]) -> None:
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Journal Entry"
        header_rows = [
            ("رقم القيد", str(entry.get("entry_id") or "")),
            ("العميل", str(engagement_file.client_name or "")),
            ("الفترة", str(engagement_file.fiscal_year_label or "")),
            ("التاريخ", str(entry.get("entry_date") or "")),
            ("الحالة", str(entry.get("status") or "")),
            ("نوع القيد", str(entry.get("entry_type") or "")),
            ("طبقة الأثر", str(entry.get("balance_layer_label") or self._layer_label(entry.get("balance_layer")))),
            ("البيان", str(entry.get("description") or "")),
        ]
        row_no = 1
        for label, value in header_rows:
            sheet.cell(row=row_no, column=1, value=label)
            sheet.cell(row=row_no, column=2, value=value)
            row_no += 1
        row_no += 1
        headers = ["رقم الحساب", "اسم الحساب", "البيان", "مدين", "دائن"]
        for col, value in enumerate(headers, start=1):
            sheet.cell(row=row_no, column=col, value=value)
        row_no += 1
        total_debit = 0.0
        total_credit = 0.0
        for line in self._iter_export_lines(entry):
            debit = float(line.get("debit") or 0.0)
            credit = float(line.get("credit") or 0.0)
            total_debit += debit
            total_credit += credit
            sheet.cell(row=row_no, column=1, value=str(line.get("account_code") or ""))
            sheet.cell(row=row_no, column=2, value=str(line.get("account_name") or ""))
            sheet.cell(row=row_no, column=3, value=str(line.get("description") or ""))
            sheet.cell(row=row_no, column=4, value=debit if debit else None)
            sheet.cell(row=row_no, column=5, value=credit if credit else None)
            row_no += 1
        sheet.cell(row=row_no, column=3, value="الإجمالي")
        sheet.cell(row=row_no, column=4, value=total_debit)
        sheet.cell(row=row_no, column=5, value=total_credit)
        for width_col, width in {1: 18, 2: 28, 3: 36, 4: 14, 5: 14}.items():
            sheet.column_dimensions[chr(64 + width_col)].width = width
        workbook.save(output_path)
