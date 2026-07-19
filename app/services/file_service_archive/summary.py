from __future__ import annotations

from typing import Any

from app.localization.display_labels import ARCHIVE_STATUS_LABELS, STORAGE_MODE_LABELS, format_dt, human_label
from app.models.engagement_file import EngagementFile


class FileServiceArchiveSummaryMixin:
    def get_archive_summary(self, engagement_file: EngagementFile) -> dict[str, Any]:
        versions = list(self.list_trial_balance_versions(engagement_file.id))
        current_version = self._get_current_version(engagement_file)
        archive_status = str(getattr(engagement_file, "trial_balance_archive_status", "live") or "live")
        current_storage_mode = str(getattr(current_version, "storage_mode", "live") or "live") if current_version else "none"
        has_any_current_version = current_version is not None
        can_archive = bool(has_any_current_version) and not (archive_status == "archived" and str(getattr(engagement_file, "file_status", "") or "") == "closed")
        if can_archive:
            archive_action_label = "إغلاق الملف وأرشفة نسخ الميزان"
            archive_hint = "سيُحتفظ بالنسخة الحالية فقط، وتُحفظ بصيغة JSON مع أصل مضغوط."
        elif archive_status == "archived":
            archive_action_label = "الملف مؤرشف حاليًا"
            archive_hint = "لإعادة الأرشفة ارفع نسخة ميزان جديدة أولًا حتى تصبح هناك نسخة حية قابلة للأرشفة."
        else:
            archive_action_label = "الأرشفة غير متاحة بعد"
            archive_hint = "لا يمكن تنفيذ الأرشفة قبل وجود نسخة حالية من ميزان المراجعة ونموذج معياري صالح."
        return {
            "archive_status": archive_status,
            "archive_status_label": human_label(archive_status, ARCHIVE_STATUS_LABELS),
            "archived_at": getattr(engagement_file, "trial_balance_archived_at", None),
            "archived_at_label": format_dt(getattr(engagement_file, "trial_balance_archived_at", None)),
            "final_json_available": bool(getattr(engagement_file, "trial_balance_final_json_name", None)),
            "supporting_archive_available": bool(getattr(engagement_file, "trial_balance_supporting_archive_name", None)),
            "retained_versions_count": int(getattr(engagement_file, "trial_balance_retained_versions_count", len(versions)) or 0),
            "total_versions_count": len(versions),
            "current_version_number": getattr(current_version, "version_number", None),
            "current_storage_mode": current_storage_mode,
            "current_storage_mode_label": human_label(current_storage_mode, STORAGE_MODE_LABELS, fallback="غير متوفر"),
            "current_original_name": getattr(current_version, "original_name", None) if current_version else None,
            "manifest_name": getattr(engagement_file, "trial_balance_archive_manifest_name", None),
            "final_json_name": getattr(engagement_file, "trial_balance_final_json_name", None),
            "current_compressed_name": getattr(current_version, "stored_filename", None) if current_version and getattr(current_version, "storage_mode", None) in {'archived', 'archived_gzip'} else None,
            "supporting_archive_name": getattr(engagement_file, "trial_balance_supporting_archive_name", None),
            "can_archive": can_archive,
            "archive_action_label": archive_action_label,
            "archive_hint": archive_hint,
            "can_reopen": archive_status == "archived" or str(getattr(engagement_file, "file_status", "") or "") == "closed",
            "download_links": {
                "manifest": f"/files/{engagement_file.id}/archive/download/manifest" if getattr(engagement_file, "trial_balance_archive_manifest_name", None) else None,
                "final_json": f"/files/{engagement_file.id}/archive/download/final-json" if getattr(engagement_file, "trial_balance_final_json_name", None) else None,
                "current_original": f"/files/{engagement_file.id}/archive/download/current-original" if current_version and getattr(current_version, "stored_filename", None) else None,
                "supporting_archive": f"/files/{engagement_file.id}/archive/download/supporting-archive" if getattr(engagement_file, "trial_balance_supporting_archive_name", None) else None,
            },
        }
