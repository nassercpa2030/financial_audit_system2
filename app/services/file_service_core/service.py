from __future__ import annotations

from .access import FileServiceCoreAccessMixin
from .lifecycle import FileServiceCoreLifecycleMixin
from .partners import FileServiceCorePartnersMixin
from .versions import FileServiceCoreVersionsMixin


class FileServiceCoreMixin(
    FileServiceCoreLifecycleMixin,
    FileServiceCoreVersionsMixin,
    FileServiceCoreAccessMixin,
    FileServiceCorePartnersMixin,
):
    pass
