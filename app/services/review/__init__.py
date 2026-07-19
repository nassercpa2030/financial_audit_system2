"""review sub-package — split from monolithic ReviewService."""
from __future__ import annotations

from app.services.review.materiality import MaterialityMixin
from app.services.review.scope import ScopeMixin
from app.services.review.documents import DocumentsMixin


class ReviewService(MaterialityMixin, ScopeMixin, DocumentsMixin):
    def __init__(self, file_service) -> None:
        self.file_service = file_service

    def __getattr__(self, name):
        return getattr(self.file_service, name)

    def _loads(self, raw, default):
        if not raw:
            return default
        try:
            import json
            parsed = json.loads(raw)
        except Exception:
            return default
        return parsed if isinstance(parsed, type(default)) else default

    def _dumps(self, value):
        if value in (None, {}, [], ""):
            return None
        import json
        return json.dumps(value, ensure_ascii=False)


__all__ = ["ReviewService"]
