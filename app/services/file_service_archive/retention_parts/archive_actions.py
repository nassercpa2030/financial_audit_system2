from __future__ import annotations

from datetime import datetime
import shutil

from app.core.public_codes import build_public_code
from app.core.runtime_safety import managed_write, persist_entity
from app.core.storage_paths import make_upload_relative
from app.models.engagement_file import EngagementFile
from app.models.system_registry import TechnicalChangeLog

from .helpers import (
    archive_supporting_documents,
    build_archive_timestamp,
    build_current_public_code,
    compress_current_version,
    prepare_archive_workspace,
    purge_previous_versions,
    safe_original_name,
    write_final_json,
    write_manifest,
)


def archive_trial_balance_retention(service, engagement_file: EngagementFile, *, changed_by_label: str | None = None) -> EngagementFile:
    current_version = service._get_current_version(engagement_file)
    if current_version is None:
        raise ValueError("لا يمكن أرشفة الملف قبل وجود نسخة حالية من ميزان المراجعة.")

    standard_model = service.get_trial_balance_standardized_model(engagement_file)
    if not standard_model or not standard_model.get("available"):
        raise ValueError("تعذر بناء النموذج المعياري للنسخة الحالية، لذلك لم تتم الأرشفة.")

    uploads_root, archive_root, tb_archive_dir, attachments_archive_dir = prepare_archive_workspace(engagement_file.id)
    timestamp = build_archive_timestamp()
    current_public_code = build_current_public_code(current_version)
    compressed_relative = compress_current_version(
        uploads_root,
        tb_archive_dir,
        current_version,
        current_public_code,
        timestamp,
        safe_original_name(current_version.original_name),
    )
    final_json_path = write_final_json(uploads_root, tb_archive_dir, engagement_file, current_version, current_public_code, standard_model, timestamp)
    supporting_archive_relative = archive_supporting_documents(uploads_root, attachments_archive_dir, engagement_file, timestamp)
    all_versions, purged_versions = purge_previous_versions(service, uploads_root, current_version)
    manifest_path = write_manifest(uploads_root, archive_root, engagement_file, current_version, current_public_code, compressed_relative, final_json_path, supporting_archive_relative, purged_versions, timestamp)

    service._seed_standardized_account_memory(
        engagement_file=engagement_file,
        current_version=current_version,
        standard_model=standard_model,
        source_json_name=make_upload_relative(final_json_path),
    )

    old_status = engagement_file.file_status
    old_archive_status = str(getattr(engagement_file, "trial_balance_archive_status", "live") or "live")
    engagement_file.file_status = "closed"
    engagement_file.trial_balance_archive_status = "archived"
    engagement_file.trial_balance_archived_at = datetime.utcnow()
    engagement_file.trial_balance_archive_manifest_name = make_upload_relative(manifest_path)
    engagement_file.trial_balance_final_json_name = make_upload_relative(final_json_path)
    if supporting_archive_relative:
        engagement_file.trial_balance_supporting_archive_name = supporting_archive_relative
    engagement_file.trial_balance_retained_versions_count = 1
    engagement_file.trial_balance_stored_name = compressed_relative

    current_version.stored_filename = compressed_relative
    current_version.storage_mode = "archived_gzip"
    current_version.archived_at = engagement_file.trial_balance_archived_at
    service.repository.session.add(current_version)
    service.repository.session.add(engagement_file)
    service.repository.session.flush()

    change_rows = [
        TechnicalChangeLog(entity_name="engagement_files", entity_id=engagement_file.id, entity_public_code=engagement_file.public_code, action_key="archive", field_name="file_status", old_value=old_status, new_value=engagement_file.file_status, changed_by_label=changed_by_label),
        TechnicalChangeLog(entity_name="engagement_files", entity_id=engagement_file.id, entity_public_code=engagement_file.public_code, action_key="archive", field_name="trial_balance_archive_status", old_value=old_archive_status, new_value="archived", changed_by_label=changed_by_label),
        TechnicalChangeLog(entity_name="engagement_files", entity_id=engagement_file.id, entity_public_code=engagement_file.public_code, action_key="archive", field_name="retained_trial_balance_versions", old_value=str(len(all_versions)), new_value="1", changed_by_label=changed_by_label),
    ]
    for row in change_rows:
        service.repository.session.add(row)
    service.repository.session.flush()
    for row in change_rows:
        if not row.public_code:
            row.public_code = build_public_code("CHG", row.id)

    standardized_dir = uploads_root / "tb_standardized" / f"file_{engagement_file.id}"
    if standardized_dir.exists() and standardized_dir.is_dir():
        shutil.rmtree(standardized_dir, ignore_errors=True)

    with managed_write(service.repository.session, operation='file_service.archive_trial_balance_retention'):
        return persist_entity(service.repository.session, engagement_file)
