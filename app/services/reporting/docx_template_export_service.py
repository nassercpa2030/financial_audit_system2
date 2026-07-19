from __future__ import annotations

import re
import shutil
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from docx import Document


@dataclass(frozen=True)
class DOCXExportResult:
    output_path: Path
    filename: str


class DOCXTemplateExportService:
    """DOCX export service for the approved company Word template."""

    TEMPLATE_PATH = Path("app/report_templates/docx/company_financial_statements_ar_two_years.docx")
    TEMPLATE_COMPANY_PATTERN = re.compile(
        "\u0634\u0631\u0643\u0629\\s+\u0632\u0647\u0631\u0629\\s+\u0627\u0644\u0645\u062f\u064a\u0646\u0629"
    )

    ARABIC_MONTHS = {
        1: "\u064a\u0646\u0627\u064a\u0631",
        2: "\u0641\u0628\u0631\u0627\u064a\u0631",
        3: "\u0645\u0627\u0631\u0633",
        4: "\u0623\u0628\u0631\u064a\u0644",
        5: "\u0645\u0627\u064a\u0648",
        6: "\u064a\u0648\u0646\u064a\u0648",
        7: "\u064a\u0648\u0644\u064a\u0648",
        8: "\u0623\u063a\u0633\u0637\u0633",
        9: "\u0633\u0628\u062a\u0645\u0628\u0631",
        10: "\u0623\u0643\u062a\u0648\u0628\u0631",
        11: "\u0646\u0648\u0641\u0645\u0628\u0631",
        12: "\u062f\u064a\u0633\u0645\u0628\u0631",
    }

    def export_template_copy(
        self,
        *,
        file_id: int,
        company_name: str | None = None,
        period_end: date | None = None,
        fiscal_year_label: str | None = None,
        template_code: str = "company_financial_statements_ar_two_years",
        report_library_context=None,
    ) -> DOCXExportResult:
        if not self.TEMPLATE_PATH.exists():
            raise FileNotFoundError(f"DOCX template not found: {self.TEMPLATE_PATH}")

        safe_company = (company_name or f"file_{file_id}").strip() or f"file_{file_id}"
        safe_company = "".join(ch if ch.isalnum() or ch in ("_", "-", " ") else "_" for ch in safe_company)
        safe_company = safe_company.replace(" ", "_")

        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        filename = f"{safe_company}_{template_code}_{timestamp}.docx"

        output_dir = Path("uploads") / "reports" / "docx" / str(file_id)
        output_dir.mkdir(parents=True, exist_ok=True)

        output_path = output_dir / filename
        shutil.copyfile(self.TEMPLATE_PATH, output_path)

        self._populate_basic_file_identity(
            output_path,
            company_name=company_name,
            period_end=period_end,
            fiscal_year_label=fiscal_year_label,
        )

        if report_library_context is not None:
            self._append_report_library_context(
                output_path,
                report_library_context=report_library_context,
            )

        return DOCXExportResult(output_path=output_path, filename=filename)

    def _populate_basic_file_identity(
        self,
        docx_path: Path,
        *,
        company_name: str | None,
        period_end: date | None,
        fiscal_year_label: str | None,
    ) -> None:
        replacements = self._build_basic_replacements(period_end=period_end)
        company_name = (company_name or "").strip()

        if not replacements and not company_name:
            return

        document = Document(str(docx_path))

        for paragraph in document.paragraphs:
            self._replace_in_paragraph(paragraph, replacements, company_name=company_name)

        for table in document.tables:
            for row in table.rows:
                for cell in row.cells:
                    for paragraph in cell.paragraphs:
                        self._replace_in_paragraph(paragraph, replacements, company_name=company_name)

            self._correct_eos_note_table_dates(table, replacements)

        document.save(str(docx_path))

    def _build_basic_replacements(self, *, period_end: date | None) -> dict[str, str]:
        if period_end is None:
            return {}

        previous_period_end = date(period_end.year - 1, period_end.month, period_end.day)
        current_period_start = previous_period_end + timedelta(days=1)
        previous_period_start = date(
            current_period_start.year - 1,
            current_period_start.month,
            current_period_start.day,
        )

        current_end = self._format_arabic_date(period_end)
        previous_end = self._format_arabic_date(previous_period_end)
        current_start = self._format_arabic_date(current_period_start)
        previous_start = self._format_arabic_date(previous_period_start)

        current_end_no_m = current_end.replace(" \u0645", "")
        previous_end_no_m = previous_end.replace(" \u0645", "")
        current_start_no_m = current_start.replace(" \u0645", "")
        previous_start_no_m = previous_start.replace(" \u0645", "")

        current_end_numeric = period_end.strftime("%d/%m/%Y")
        previous_end_numeric = previous_period_end.strftime("%d/%m/%Y")

        fiscal_year_description = (
            "\u062a\u0628\u062f\u0623 \u0627\u0644\u0633\u0646\u0629 \u0627\u0644\u0645\u0627\u0644\u064a\u0629 \u0641\u064a "
            + current_start_no_m
            + " \u0648\u062a\u0646\u062a\u0647\u064a \u0641\u064a "
            + current_end_no_m
        )

        return {
            "\u0033\u0031 \u062f\u064a\u0633\u0645\u0628\u0631 \u0032\u0030\u0032\u0035 \u0645": current_end,
            "\u0033\u0031 \u062f\u064a\u0633\u0645\u0628\u0631 \u0032\u0030\u0032\u0035\u0645": current_end.replace(" \u0645", "\u0645"),
            "\u0033\u0031 \u062f\u064a\u0633\u0645\u0628\u0631 \u0032\u0030\u0032\u0035": current_end_no_m,

            "\u0033\u0031 \u062f\u064a\u0633\u0645\u0628\u0631 \u0032\u0030\u0032\u0034 \u0645": previous_end,
            "\u0033\u0031 \u062f\u064a\u0633\u0645\u0628\u0631 \u0032\u0030\u0032\u0034\u0645": previous_end.replace(" \u0645", "\u0645"),
            "\u0033\u0031 \u062f\u064a\u0633\u0645\u0628\u0631 \u0032\u0030\u0032\u0034": previous_end_no_m,

            "\u0030\u0031\u064a\u0646\u0627\u064a\u0631 \u0032\u0030\u0032\u0035 \u0645": current_start.replace("01 ", "01"),
            "\u0030\u0031\u064a\u0646\u0627\u064a\u0631 \u0032\u0030\u0032\u0035": current_start_no_m,
            "\u0030\u0031 \u064a\u0646\u0627\u064a\u0631 \u0032\u0030\u0032\u0035 \u0645": current_start,
            "\u0030\u0031 \u064a\u0646\u0627\u064a\u0631 \u0032\u0030\u0032\u0035\u0645": current_start.replace(" \u0645", "\u0645"),
            "\u0030\u0031 \u064a\u0646\u0627\u064a\u0631 \u0032\u0030\u0032\u0035": current_start_no_m,

            "\u0030\u0031\u064a\u0646\u0627\u064a\u0631 \u0032\u0030\u0032\u0034 \u0645": previous_start.replace("01 ", "01"),
            "\u0030\u0031\u064a\u0646\u0627\u064a\u0631 \u0032\u0030\u0032\u0034": previous_start_no_m,
            "\u0030\u0031 \u064a\u0646\u0627\u064a\u0631 \u0032\u0030\u0032\u0034 \u0645": previous_start,
            "\u0030\u0031 \u064a\u0646\u0627\u064a\u0631 \u0032\u0030\u0032\u0034\u0645": previous_start.replace(" \u0645", "\u0645"),
            "\u0030\u0031 \u064a\u0646\u0627\u064a\u0631 \u0032\u0030\u0032\u0034": previous_start_no_m,

            "31/12/2025": current_end_numeric,
            "31 / 12 / 2025": current_end_numeric.replace("/", " / "),
            "31/12/2024": previous_end_numeric,
            "31 / 12 / 2024": previous_end_numeric.replace("/", " / "),

            "\u062a\u0628\u062f\u0623 \u0645\u0646  \u0628\u062f\u0627\u064a\u0629 \u064a\u0646\u0627\u064a\u0631 \u0648\u062a\u0646\u062a\u0647\u064a \u0641\u064a \u0646\u0647\u0627\u064a\u0629 \u062f\u064a\u0633\u0645\u0628\u0631 \u0645\u0646 \u0643\u0644 \u0639\u0627\u0645": fiscal_year_description,
            "\u062a\u0628\u062f\u0623 \u0645\u0646 \u0628\u062f\u0627\u064a\u0629 \u064a\u0646\u0627\u064a\u0631 \u0648\u062a\u0646\u062a\u0647\u064a \u0641\u064a \u0646\u0647\u0627\u064a\u0629 \u062f\u064a\u0633\u0645\u0628\u0631 \u0645\u0646 \u0643\u0644 \u0639\u0627\u0645": fiscal_year_description,
        }

    def _correct_eos_note_table_dates(self, table, replacements: dict[str, str]) -> None:
        table_text = "\n".join(
            paragraph.text
            for row in table.rows
            for cell in row.cells
            for paragraph in cell.paragraphs
        )

        if "\u0645\u062e\u0635\u0635 \u0645\u0643\u0627\u0641\u0623\u0629 \u0646\u0647\u0627\u064a\u0629 \u0627\u0644\u062e\u062f\u0645\u0629" not in table_text:
            return

        current_end = replacements.get(
            "\u0033\u0031 \u062f\u064a\u0633\u0645\u0628\u0631 \u0032\u0030\u0032\u0035 \u0645"
        )
        previous_start = replacements.get(
            "\u0030\u0031 \u064a\u0646\u0627\u064a\u0631 \u0032\u0030\u0032\u0034 \u0645"
        )

        if not current_end or not previous_start:
            return

        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    if previous_start in paragraph.text:
                        for run in paragraph.runs:
                            run.text = run.text.replace(previous_start, current_end)

    def _append_report_library_context(self, docx_path: Path, *, report_library_context) -> None:
        document = Document(str(docx_path))

        rendered_sections = []

        for section_title, items in self._build_report_library_docx_sections(
            report_library_context
        ):
            rendered_items = []

            for item in items:
                title = (
                    getattr(item, "title_ar", "") or ""
                ).strip()

                body = self._resolve_report_library_body(
                    report_library_context,
                    item,
                )

                paragraphs = self._split_report_library_body(body)

                if not paragraphs:
                    continue

                rendered_items.append(
                    (title, paragraphs)
                )

            if rendered_items:
                rendered_sections.append(
                    (section_title, rendered_items)
                )

        if not rendered_sections:
            return

        document.add_page_break()

        self._add_report_library_title(
            document,
            "\u0645\u062d\u062a\u0648\u0649 \u0645\u062d\u0631\u0631 \u0627\u0644\u062a\u0642\u0631\u064a\u0631",
        )

        for section_title, rendered_items in rendered_sections:
            self._add_report_library_title(
                document,
                section_title,
            )

            for title, paragraphs in rendered_items:
                if title:
                    self._add_report_library_subtitle(
                        document,
                        title,
                    )

                for paragraph_text in paragraphs:
                    document.add_paragraph(
                        paragraph_text
                    )

        document.save(str(docx_path))

    def _add_report_library_title(self, document, text: str) -> None:
        paragraph = document.add_paragraph()
        run = paragraph.add_run(text)
        run.bold = True

    def _add_report_library_subtitle(self, document, text: str) -> None:
        paragraph = document.add_paragraph()
        run = paragraph.add_run(text)
        run.bold = True

    def _build_report_library_docx_sections(self, report_library_context) -> list[tuple[str, list]]:
        settings = report_library_context.settings

        opinion_items = self._select_single_report_library_item(
            report_library_context.opinion_items,
            getattr(settings, "opinion_code", None),
        )
        opinion_basis_items = self._select_single_report_library_item(
            report_library_context.opinion_basis_items,
            getattr(settings, "opinion_basis_code", None),
        )

        policy_items = self._select_multiple_report_library_items(
            report_library_context.policy_items,
            report_library_context.selected_policy_codes,
        )
        note_items = self._select_multiple_report_library_items(
            report_library_context.note_items,
            report_library_context.selected_note_codes,
        )

        return [
            ("\u0627\u0644\u0631\u0623\u064a", opinion_items),
            ("\u0623\u0633\u0627\u0633 \u0627\u0644\u0631\u0623\u064a", opinion_basis_items),
            ("\u0627\u0644\u0633\u064a\u0627\u0633\u0627\u062a \u0627\u0644\u0645\u062d\u0627\u0633\u0628\u064a\u0629", policy_items),
            ("\u0627\u0644\u0625\u064a\u0636\u0627\u062d\u0627\u062a \u062d\u0648\u0644 \u0627\u0644\u0642\u0648\u0627\u0626\u0645 \u0627\u0644\u0645\u0627\u0644\u064a\u0629", note_items),
        ]

    def _select_single_report_library_item(self, items: list, selected_code: str | None) -> list:
        if selected_code:
            for item in items:
                if getattr(item, "code", None) == selected_code:
                    return [item]

        for item in items:
            if getattr(item, "is_default", False):
                return [item]

        return items[:1]

    def _select_multiple_report_library_items(self, items: list, selected_codes: list[str]) -> list:
        if not selected_codes:
            return [item for item in items if getattr(item, "is_default", False)]

        selected_set = set(selected_codes)
        return [item for item in items if getattr(item, "code", None) in selected_set]

    def _resolve_report_library_body(self, report_library_context, item) -> str:
        code = getattr(item, "code", "")
        overrides = report_library_context.custom_overrides or {}
        override = overrides.get(code)

        if isinstance(override, dict) and "body_ar" in override:
            return str(
                override.get("body_ar") or ""
            ).strip()

        return str(
            getattr(item, "body_ar", "") or ""
        ).strip()

    def _split_report_library_body(self, body: str) -> list[str]:
        return [
            line.strip()
            for line in (body or "").splitlines()
            if line.strip()
        ]


    def _format_arabic_date(self, value: date) -> str:
        month_name = self.ARABIC_MONTHS[value.month]
        return f"{value.day:02d} {month_name} {value.year} \u0645"

    def _replace_text_non_cascading(self, text: str, replacements: dict[str, str]) -> str:
        if not text or not replacements:
            return text

        pattern = re.compile("|".join(
            re.escape(key)
            for key in sorted(replacements.keys(), key=len, reverse=True)
        ))

        return pattern.sub(lambda match: replacements[match.group(0)], text)

    def _correct_statement_heading_dates(self, text: str, replacements: dict[str, str]) -> str:
        if not text or not replacements:
            return text

        current_end_key = "\u0033\u0031 \u062f\u064a\u0633\u0645\u0628\u0631 \u0032\u0030\u0032\u0035 \u0645"
        current_start_key = "\u0030\u0031 \u064a\u0646\u0627\u064a\u0631 \u0032\u0030\u0032\u0035 \u0645"

        current_end = replacements.get(current_end_key)
        current_start = replacements.get(current_start_key)

        if not current_end:
            return text

        date_pattern = r"\d{2}\s*\S+\s+\d{4}\s*\u0645?"

        phrases_for_current_end = [
            "\u0627\u0644\u0642\u0648\u0627\u0626\u0645 \u0627\u0644\u0645\u0627\u0644\u064a\u0629 \u0643\u0645\u0627 \u0641\u064a",
            "\u0642\u0627\u0626\u0645\u0629 \u0627\u0644\u0645\u0631\u0643\u0632 \u0627\u0644\u0645\u0627\u0644\u064a \u0643\u0645\u0627 \u0641\u064a",
            "\u0644\u0644\u0633\u0646\u0629 \u0627\u0644\u0645\u0627\u0644\u064a\u0629 \u0627\u0644\u0645\u0646\u062a\u0647\u064a\u0629 \u0641\u064a",
            "\u0644\u0644\u0633\u0646\u0629 \u0627\u0644\u0645\u0646\u062a\u0647\u064a\u0629 \u0641\u064a",
            "\u0627\u0644\u0633\u0646\u0629 \u0627\u0644\u0645\u0627\u0644\u064a\u0629 \u0627\u0644\u0645\u0646\u062a\u0647\u064a\u0629 \u0641\u064a",
            "\u0627\u0644\u0633\u0646\u0629 \u0627\u0644\u0645\u0646\u062a\u0647\u064a\u0629 \u0641\u064a",
            "\u0643\u0645\u0627 \u0641\u064a",
            "\u0643\u0645\u0640\u0640\u0640\u0640\u0627 \u0641\u064a",
        ]

        for phrase in phrases_for_current_end:
            text = re.sub(
                f"({re.escape(phrase)}\\s*){date_pattern}",
                lambda match: match.group(1) + current_end,
                text,
            )

        if current_start:
            period_from = "\u0644\u0644\u0641\u062a\u0631\u0629 \u0645\u0646"
            until = "\u062d\u062a\u0649"
            current_end_no_space_m = current_end.replace(" \u0645", "\u0645")
            text = re.sub(
                f"({re.escape(period_from)}\\s*){date_pattern}(\\s*{re.escape(until)}\\s*){date_pattern}",
                lambda match: match.group(1) + current_start + match.group(2) + current_end_no_space_m,
                text,
            )

        # Note 12 in the legacy Word template may carry the comparative opening date
        # in a column header. For standard note tables, normalize that header to the
        # current reporting date when the row context is end-of-service provision.
        if "\u0645\u062e\u0635\u0635 \u0645\u0643\u0627\u0641\u0623\u0629 \u0646\u0647\u0627\u064a\u0629 \u0627\u0644\u062e\u062f\u0645\u0629" in text:
            previous_start = replacements.get("\u0030\u0031 \u064a\u0646\u0627\u064a\u0631 \u0032\u0030\u0032\u0034 \u0645")
            if previous_start and current_end:
                text = text.replace(previous_start, current_end)

        return text

    def _correct_fiscal_year_description(self, text: str, replacements: dict[str, str]) -> str:
        if not text or "\u0627\u0644\u0633\u0646\u0629 \u0627\u0644\u0645\u0627\u0644\u064a\u0629" not in text:
            return text

        current_start_key = "\u0030\u0031 \u064a\u0646\u0627\u064a\u0631 \u0032\u0030\u0032\u0035 \u0645"
        current_end_key = "\u0033\u0031 \u062f\u064a\u0633\u0645\u0628\u0631 \u0032\u0030\u0032\u0035 \u0645"

        current_start = replacements.get(current_start_key)
        current_end = replacements.get(current_end_key)
        if not current_start or not current_end:
            return text

        current_start = current_start.replace(" \u0645", "")
        current_end = current_end.replace(" \u0645", "")

        description = (
            "\u062a\u0628\u062f\u0623 \u0627\u0644\u0633\u0646\u0629 \u0627\u0644\u0645\u0627\u0644\u064a\u0629 \u0641\u064a "
            + current_start
            + " \u0648\u062a\u0646\u062a\u0647\u064a \u0641\u064a "
            + current_end
        )

        return re.sub(
            r"(\u0627\u0644\u0633\u0646\u0629\s+\u0627\u0644\u0645\u0627\u0644\u064a\u0629\s*:\s*).*$",
            lambda match: match.group(1) + description,
            text,
        )

    def _replace_in_paragraph(
        self,
        paragraph,
        replacements: dict[str, str],
        *,
        company_name: str,
    ) -> None:
        if not paragraph.runs:
            return

        full_text = "".join(run.text for run in paragraph.runs)
        new_text = full_text

        if company_name:
            new_text = self.TEMPLATE_COMPANY_PATTERN.sub(company_name, new_text)

        new_text = self._replace_text_non_cascading(new_text, replacements)
        new_text = self._correct_statement_heading_dates(new_text, replacements)
        new_text = self._correct_fiscal_year_description(new_text, replacements)

        if new_text == full_text:
            return

        first_run = paragraph.runs[0]
        for run in paragraph.runs:
            run.text = ""

        first_run.text = new_text
