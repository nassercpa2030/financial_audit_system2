"""Account notes and documents management extracted from ReviewService."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

from fastapi import UploadFile

from app.core.settings import settings
from app.core.storage_paths import make_upload_relative
from app.models.access_control import User
from app.models.engagement_file import EngagementFile


class DocumentsMixin:
    """Methods for managing review notes and uploaded documents per account."""

    def _load_notes_state(self, engagement_file: EngagementFile) -> dict[str, Any]:
        return self._loads(getattr(engagement_file, "review_notes_json", None), {"accounts": {}})

    def _save_notes_state(self, engagement_file: EngagementFile, payload: dict[str, Any]) -> EngagementFile:
        engagement_file.review_notes_json = self._dumps(payload)
        return self.repository.save(engagement_file)

    def _load_documents_state(self, engagement_file: EngagementFile) -> dict[str, Any]:
        return self._loads(getattr(engagement_file, "review_documents_json", None), {"accounts": {}})

    def _save_documents_state(self, engagement_file: EngagementFile, payload: dict[str, Any]) -> EngagementFile:
        engagement_file.review_documents_json = self._dumps(payload)
        return self.repository.save(engagement_file)

    def add_account_note(self, engagement_file: EngagementFile, *, row_uid: str, note_type: str, note_text: str, current_user: User | None) -> EngagementFile:
        payload = self._load_notes_state(engagement_file)
        accounts = payload.setdefault("accounts", {})
        account_notes = accounts.setdefault(row_uid, [])
        account_notes.append({
            "type": note_type,
            "type_label": "ملاحظات المراجع" if note_type == "reviewer" else "اعتماد/ملاحظات الجودة",
            "author": getattr(current_user, "full_name", None) or getattr(current_user, "username", None) or "",
            "role": getattr(getattr(current_user, "role", None), "name_ar", "") if current_user else "",
            "created_at": datetime.utcnow().strftime("%Y-%m-%d %H:%M"),
            "text": note_text.strip(),
        })
        return self._save_notes_state(engagement_file, payload)

    def add_account_document(self, engagement_file: EngagementFile, *, row_uid: str, upload: UploadFile, current_user: User | None) -> EngagementFile:
        filename = str(getattr(upload, "filename", "") or "").strip()
        if not filename:
            raise ValueError("اختر مستند الفحص أولًا.")
        root = Path(settings.UPLOADS_DIR) / "review_documents" / f"file_{engagement_file.id}" / row_uid
        root.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        safe_name = "".join(ch if ch.isalnum() or ch in {'.', '_', '-'} else '_' for ch in filename)
        target = root / f"{timestamp}_{safe_name}"
        content = upload.file.read()
        if not content:
            raise ValueError("المستند المرفوع فارغ.")
        target.write_bytes(content)
        payload = self._load_documents_state(engagement_file)
        accounts = payload.setdefault("accounts", {})
        docs = accounts.setdefault(row_uid, [])
        docs.append({
            "name": safe_name,
            "stored_name": make_upload_relative(target),
            "uploaded_at": datetime.utcnow().strftime("%Y-%m-%d %H:%M"),
            "uploaded_by": getattr(current_user, "full_name", None) or getattr(current_user, "username", None) or "",
        })
        return self._save_documents_state(engagement_file, payload)
