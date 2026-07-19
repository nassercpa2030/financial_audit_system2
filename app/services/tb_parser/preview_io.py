from __future__ import annotations

from .preview_io_parts import TBParserPreviewBuildMixin, TBParserPreviewExtractMixin, TBParserPreviewReaderMixin


class TBParserPreviewIOMixin(
    TBParserPreviewBuildMixin,
    TBParserPreviewExtractMixin,
    TBParserPreviewReaderMixin,
):
    pass
