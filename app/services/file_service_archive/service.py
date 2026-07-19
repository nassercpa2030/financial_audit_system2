from __future__ import annotations

from .memory_seed import FileServiceArchiveMemorySeedMixin
from .retention import FileServiceArchiveRetentionMixin
from .summary import FileServiceArchiveSummaryMixin


class FileServiceArchiveMixin(
    FileServiceArchiveRetentionMixin,
    FileServiceArchiveMemorySeedMixin,
    FileServiceArchiveSummaryMixin,
):
    pass
