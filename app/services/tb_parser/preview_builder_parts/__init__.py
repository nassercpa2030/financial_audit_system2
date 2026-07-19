from .payload import TBParserPreviewPayloadMixin
from .standardized import TBParserPreviewStandardizedMixin


class TBParserPreviewBuilderMixin(
    TBParserPreviewPayloadMixin,
    TBParserPreviewStandardizedMixin,
):
    pass


__all__ = ["TBParserPreviewBuilderMixin"]
