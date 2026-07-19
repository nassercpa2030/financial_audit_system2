from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

from app.core.settings import BASE_DIR
from app.services.statements.base import StatementFormattingMixin


class ODTBaseMixin(StatementFormattingMixin):
    def __init__(self) -> None:
        self.templates_dir = BASE_DIR / "report_templates" / "odt"
        self.output_dir = BASE_DIR / "uploads" / "reports"
        self.templates_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def list_templates(self) -> list[dict[str, Any]]:
        template_path = self.ensure_default_template(self.TEMPLATE_CODE)
        return [
            {
                "code": self.TEMPLATE_CODE,
                "title": self.TEMPLATE_TITLE,
                "description": self.TEMPLATE_DESCRIPTION,
                "language": "ar",
                "engine": "structured-odt-v1",
                "template_path": str(template_path.relative_to(BASE_DIR)),
                "template_name": template_path.name,
                "blocks": list(self.BLOCK_MARKERS.keys()),
            }
        ]

    def build_reports_context(self, engagement_file, workspace: dict[str, Any]) -> dict[str, Any]:
        template_info = self.list_templates()[0]
        export_dir = self.output_dir / f"file_{engagement_file.id}"
        export_dir.mkdir(parents=True, exist_ok=True)
        exports = sorted(export_dir.glob("*.odt"), key=lambda item: item.stat().st_mtime, reverse=True)
        latest = exports[0] if exports else None
        return {
            "available": bool(workspace and workspace.get("available")),
            "engine": "structured-odt-v1",
            "template": template_info,
            "template_path": template_info["template_path"],
            "template_name": template_info["template_name"],
            "blocks": template_info["blocks"],
            "latest_export_name": latest.name if latest else "",
            "latest_export_relative_path": str(latest.relative_to(BASE_DIR)) if latest else "",
            "latest_exported_at": datetime.fromtimestamp(latest.stat().st_mtime).strftime("%Y-%m-%d %H:%M") if latest else "",
            "can_export": bool(workspace and workspace.get("available")),
            "notes": [
                "القالب الحالي تأسيسي لكنه فعلي: يولّد ملف ODT من القوائم والإيضاحات النهائية داخل النظام.",
                "المنطق المحاسبي يبقى داخل البرنامج، بينما القالب يستقبل المخرجات النهائية قبل الطباعة.",
                "بنية القالب تعتمد على markers داخل content.xml لتسهيل استبدال الكتل لاحقًا بقوالب ODT أكثر احترافية دون المساس بالمحرك.",
            ],
        }

    def _slugify_filename(self, value: str) -> str:
        cleaned = "".join(ch if ch.isalnum() or ch in {"-", "_", " "} else "_" for ch in str(value or "").strip())
        cleaned = "_".join(part for part in cleaned.split() if part)
        return cleaned or "financial_statements"

    def _display(self, value: Any) -> str:
        text = str(value or "").strip()
        return text or "-"

    def _p(self, text: str, style_name: str = "PBody") -> str:
        return f'<text:p text:style-name="{style_name}">{escape(str(text or ""))}</text:p>'

    def _page_break(self) -> str:
        return '<text:p text:style-name="PPageBreak"/>'

    def _table_row(self, cells: list[str], *, cell_style: str = "TableCell", numeric_cells: set[int] | None = None) -> str:
        numeric_cells = numeric_cells or set()
        rendered = []
        for idx, cell in enumerate(cells):
            style_name = "TableNumberCell" if idx in numeric_cells else cell_style
            rendered.append(
                f'<table:table-cell table:style-name="{style_name}" office:value-type="string">'
                f'<text:p text:style-name="PBody">{escape(str(cell or ""))}</text:p>'
                f'</table:table-cell>'
            )
        return f'<table:table-row>{"".join(rendered)}</table:table-row>'

    def _table(self, name: str, headers: list[str], rows: list[dict[str, Any]]) -> str:
        columns = len(headers)
        pieces = [f'<table:table table:name="{escape(name)}" table:style-name="TableMain">']
        pieces.append(f'<table:table-column table:number-columns-repeated="{columns}"/>')
        pieces.append(self._table_row(headers, cell_style="TableHeaderCell", numeric_cells={idx for idx in range(1, columns)}))
        for row in rows:
            cells = row.get("cells", [])
            style_name = row.get("style", "TableCell")
            numeric_cells = set(row.get("numeric_cells", []))
            pieces.append(self._table_row(cells, cell_style=style_name, numeric_cells=numeric_cells))
        pieces.append('</table:table>')
        return "".join(pieces)
