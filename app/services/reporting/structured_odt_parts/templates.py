from __future__ import annotations

from pathlib import Path
import zipfile


class ODTTemplateMixin:
    def export_financial_statements_odt(self, engagement_file, workspace: dict[str, object], *, template_code: str | None = None) -> Path:
        if not workspace or not workspace.get("available"):
            raise ValueError("لا يمكن إنشاء ملف ODT قبل اكتمال النموذج المعياري والقوائم الأولية.")
        template_code = (template_code or self.TEMPLATE_CODE).strip() or self.TEMPLATE_CODE
        if template_code != self.TEMPLATE_CODE:
            raise ValueError("رمز قالب ODT المطلوب غير مدعوم في هذه النسخة.")

        template_path = self.ensure_default_template(template_code)
        rendered_blocks = self._build_rendered_blocks(engagement_file, workspace)
        safe_client = self._slugify_filename(getattr(engagement_file, "client_name", "financial-statements"))
        period_label = self._slugify_filename(getattr(engagement_file, "fiscal_year_label", "period"))
        export_dir = self.output_dir / f"file_{engagement_file.id}"
        export_dir.mkdir(parents=True, exist_ok=True)
        output_path = export_dir / f"{safe_client}_{period_label}_{template_code}.odt"
        self._render_template(template_path, output_path, rendered_blocks)
        return output_path

    def ensure_default_template(self, template_code: str) -> Path:
        if template_code != self.TEMPLATE_CODE:
            raise ValueError("رمز قالب ODT المطلوب غير مدعوم في هذه النسخة.")
        template_path = self.templates_dir / f"{template_code}.odt"
        if template_path.exists():
            return template_path
        self._write_default_template(template_path)
        return template_path

    def _render_template(self, template_path: Path, output_path: Path, blocks: dict[str, str]) -> None:
        with zipfile.ZipFile(template_path, "r") as source_zip, zipfile.ZipFile(output_path, "w") as target_zip:
            for item in source_zip.infolist():
                data = source_zip.read(item.filename)
                if item.filename == "content.xml":
                    text = data.decode("utf-8")
                    for marker, fragment in blocks.items():
                        text = text.replace(marker, fragment)
                    data = text.encode("utf-8")
                compress_type = zipfile.ZIP_STORED if item.filename == "mimetype" else zipfile.ZIP_DEFLATED
                target_zip.writestr(item.filename, data, compress_type=compress_type)

    def _write_default_template(self, template_path: Path) -> None:
        content_xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<office:document-content
    xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0"
    xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0"
    xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0"
    xmlns:style="urn:oasis:names:tc:opendocument:xmlns:style:1.0"
    xmlns:fo="urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0"
    office:version="1.2">
  <office:automatic-styles>
    <style:style style:name="PTitle" style:family="paragraph"><style:paragraph-properties fo:text-align="center" fo:margin-bottom="0.3cm"/><style:text-properties fo:font-size="18pt" fo:font-weight="bold"/></style:style>
    <style:style style:name="PHeading1" style:family="paragraph"><style:paragraph-properties fo:text-align="end" fo:margin-top="0.45cm" fo:margin-bottom="0.2cm"/><style:text-properties fo:font-size="15pt" fo:font-weight="bold"/></style:style>
    <style:style style:name="PHeading2" style:family="paragraph"><style:paragraph-properties fo:text-align="end" fo:margin-top="0.25cm" fo:margin-bottom="0.15cm"/><style:text-properties fo:font-size="12pt" fo:font-weight="bold"/></style:style>
    <style:style style:name="PHeading3" style:family="paragraph"><style:paragraph-properties fo:text-align="end" fo:margin-top="0.2cm" fo:margin-bottom="0.1cm"/><style:text-properties fo:font-size="10.5pt" fo:font-weight="bold"/></style:style>
    <style:style style:name="PBody" style:family="paragraph"><style:paragraph-properties fo:text-align="end" fo:margin-bottom="0.08cm"/><style:text-properties fo:font-size="10pt"/></style:style>
    <style:style style:name="PBodyStrong" style:family="paragraph"><style:paragraph-properties fo:text-align="end" fo:margin-bottom="0.12cm"/><style:text-properties fo:font-size="10pt" fo:font-weight="bold"/></style:style>
    <style:style style:name="PMuted" style:family="paragraph"><style:paragraph-properties fo:text-align="end" fo:margin-bottom="0.08cm"/><style:text-properties fo:font-size="9pt" fo:color="#666666"/></style:style>
    <style:style style:name="PPageBreak" style:family="paragraph"><style:paragraph-properties fo:break-before="page"/></style:style>
    <style:style style:name="TableMain" style:family="table"><style:table-properties table:border-model="collapsing" style:width="17cm" table:align="margins"/></style:style>
    <style:style style:name="TableHeaderCell" style:family="table-cell"><style:table-cell-properties fo:border="0.06pt solid #666666" fo:background-color="#F4E6D0" fo:padding="0.06cm"/><style:paragraph-properties fo:text-align="center"/><style:text-properties fo:font-size="9.5pt" fo:font-weight="bold"/></style:style>
    <style:style style:name="TableSectionCell" style:family="table-cell"><style:table-cell-properties fo:border="0.06pt solid #666666" fo:background-color="#FFF3DF" fo:padding="0.06cm"/><style:paragraph-properties fo:text-align="end"/><style:text-properties fo:font-size="9.5pt" fo:font-weight="bold"/></style:style>
    <style:style style:name="TableSubsectionCell" style:family="table-cell"><style:table-cell-properties fo:border="0.06pt solid #666666" fo:background-color="#EAF4FF" fo:padding="0.06cm"/><style:paragraph-properties fo:text-align="end"/><style:text-properties fo:font-size="9.2pt" fo:font-weight="bold"/></style:style>
    <style:style style:name="TableCell" style:family="table-cell"><style:table-cell-properties fo:border="0.06pt solid #666666" fo:padding="0.06cm"/><style:paragraph-properties fo:text-align="end"/><style:text-properties fo:font-size="9pt"/></style:style>
    <style:style style:name="TableNumberCell" style:family="table-cell"><style:table-cell-properties fo:border="0.06pt solid #666666" fo:padding="0.06cm"/><style:paragraph-properties fo:text-align="center"/><style:text-properties fo:font-size="9pt"/></style:style>
    <style:style style:name="TableTotalCell" style:family="table-cell"><style:table-cell-properties fo:border="0.06pt solid #666666" fo:background-color="#F7F0E3" fo:padding="0.06cm"/><style:paragraph-properties fo:text-align="end"/><style:text-properties fo:font-size="9pt" fo:font-weight="bold"/></style:style>
  </office:automatic-styles>
  <office:body>
    <office:text>
      {self.BLOCK_MARKERS['cover']}
      {self.BLOCK_MARKERS['balance_sheet']}
      {self.BLOCK_MARKERS['income_statement']}
      {self.BLOCK_MARKERS['equity_statement']}
      {self.BLOCK_MARKERS['cash_flow']}
      {self.BLOCK_MARKERS['profit_tab']}
      {self.BLOCK_MARKERS['adjusted_profit']}
      {self.BLOCK_MARKERS['zakat_bridge']}
      {self.BLOCK_MARKERS['financial_position_notes']}
      {self.BLOCK_MARKERS['income_statement_notes']}
      {self.BLOCK_MARKERS['export_meta']}
    </office:text>
  </office:body>
</office:document-content>'''
        styles_xml = '''<?xml version="1.0" encoding="UTF-8"?>
<office:document-styles xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" xmlns:style="urn:oasis:names:tc:opendocument:xmlns:style:1.0" xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" xmlns:fo="urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0" office:version="1.2"><office:styles><style:default-style style:family="paragraph"><style:paragraph-properties fo:text-align="end"/></style:default-style></office:styles></office:document-styles>'''
        meta_xml = '''<?xml version="1.0" encoding="UTF-8"?>
<office:document-meta xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" xmlns:meta="urn:oasis:names:tc:opendocument:xmlns:meta:1.0" office:version="1.2"><office:meta><meta:generator>financial-draft-system structured-odt-v1</meta:generator></office:meta></office:document-meta>'''
        settings_xml = '''<?xml version="1.0" encoding="UTF-8"?>
<office:document-settings xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" office:version="1.2"><office:settings/></office:document-settings>'''
        manifest_xml = '''<?xml version="1.0" encoding="UTF-8"?>
<manifest:manifest xmlns:manifest="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0" manifest:version="1.2"><manifest:file-entry manifest:full-path="/" manifest:media-type="application/vnd.oasis.opendocument.text"/><manifest:file-entry manifest:full-path="content.xml" manifest:media-type="text/xml"/><manifest:file-entry manifest:full-path="styles.xml" manifest:media-type="text/xml"/><manifest:file-entry manifest:full-path="meta.xml" manifest:media-type="text/xml"/><manifest:file-entry manifest:full-path="settings.xml" manifest:media-type="text/xml"/></manifest:manifest>'''
        with zipfile.ZipFile(template_path, "w") as archive:
            archive.writestr("mimetype", "application/vnd.oasis.opendocument.text", compress_type=zipfile.ZIP_STORED)
            archive.writestr("content.xml", content_xml, compress_type=zipfile.ZIP_DEFLATED)
            archive.writestr("styles.xml", styles_xml, compress_type=zipfile.ZIP_DEFLATED)
            archive.writestr("meta.xml", meta_xml, compress_type=zipfile.ZIP_DEFLATED)
            archive.writestr("settings.xml", settings_xml, compress_type=zipfile.ZIP_DEFLATED)
            archive.writestr("META-INF/manifest.xml", manifest_xml, compress_type=zipfile.ZIP_DEFLATED)
