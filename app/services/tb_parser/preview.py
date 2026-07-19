from __future__ import annotations

from .preview_builder import TBParserPreviewBuilderMixin
from .preview_detection import TBParserPreviewDetectionMixin
from .preview_io import TBParserPreviewIOMixin


class TBParserPreviewMixin(
    TBParserPreviewBuilderMixin,
    TBParserPreviewDetectionMixin,
    TBParserPreviewIOMixin,
):
    pass
