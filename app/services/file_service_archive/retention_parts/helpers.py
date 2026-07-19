from __future__ import annotations

from datetime import datetime
import gzip
import json
from pathlib import Path
import re
import shutil
from typing import Any
import zipfile

from app.core.public_codes import build_public_code
from app.core.settings import settings
from app.core.storage_paths import make_upload_relative, normalize_relative_upload_path, resolve_existing_upload_path


def prepare_archive_workspace(file_id: int):
    uploads_root = Path(settings.UPLOADS_DIR)
    archive_root = uploads_root / "archives" / f"file_{file_id}"
    tb_archive_dir = archive_root / "trial_balances"
    attachments_archive_dir = archive_root / "attachments"
    tb_archive_dir.mkdir(parents=True, exist_ok=True)
    attachments_archive_dir.mkdir(parents=True, exist_ok=True)
    return uploads_root, archive_root, tb_archive_dir, attachments_archive_dir


def build_archive_timestamp() -> str:
    return datetime.utcnow().strftime("%Y%m%d_%H%M%S")


def build_current_public_code(current_version) -> str:
    return current_version.public_code or build_public_code("TBL", current_version.id) or f"TBL-{current_version.id:06d}"


def safe_original_name(original_name: str | None) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", Path(original_name or "trial_balance.xlsx").name)


def compress_current_version(uploads_root: Path, tb_archive_dir: Path, current_version, current_public_code: str, timestamp: str, safe_name: str) -> str:
    compressed_relative = normalize_relative_upload_path(current_version.stored_filename)
    current_file_path = resolve_existing_upload_path(current_version.stored_filename, search_roots=[uploads_root / "trial_balances"]) if current_version.stored_filename else None
    if current_file_path and current_file_path.exists() and current_file_path.suffix.lower() != ".gz":
        compressed_name = f"{current_public_code}_{timestamp}_{safe_name}.gz"
        compressed_path = tb_archive_dir / compressed_name
        with open(current_file_path, "rb") as source_handle, gzip.open(compressed_path, "wb") as target_handle:
            shutil.copyfileobj(source_handle, target_handle)
        try:
            current_file_path.unlink()
        except OSError:
            pass
        compressed_relative = make_upload_relative(compressed_path)
    elif current_file_path and current_file_path.exists() and current_file_path.suffix.lower() == ".gz":
        compressed_relative = make_upload_relative(current_file_path)
    elif current_version.stored_filename:
        compressed_relative = current_version.stored_filename
    return compressed_relative


def write_final_json(uploads_root: Path, tb_archive_dir: Path, engagement_file, current_version, current_public_code: str, standard_model: dict[str, Any], timestamp: str) -> Path:
    final_json_name = f"{current_public_code}_{timestamp}_final.json"
    final_json_path = tb_archive_dir / final_json_name
    final_json_payload = {
        "exported_at": datetime.utcnow().isoformat(),
        "file": {
            "id": engagement_file.id,
            "public_code": engagement_file.public_code,
            "client_name": engagement_file.client_name,
            "fiscal_year_label": engagement_file.fiscal_year_label,
            "period_end": engagement_file.period_end.isoformat() if engagement_file.period_end else None,
        },
        "trial_balance_version": {
            "id": current_version.id,
            "public_code": current_public_code,
            "version_number": current_version.version_number,
            "original_name": current_version.original_name,
            "uploaded_at": current_version.uploaded_at.isoformat() if current_version.uploaded_at else None,
            "note": current_version.note,
            "selected_sheet": current_version.selected_sheet,
            "header_row_index": current_version.header_row_index,
        },
        "standard_model": standard_model,
    }
    final_json_path.write_text(json.dumps(final_json_payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return final_json_path


def archive_supporting_documents(uploads_root: Path, attachments_archive_dir: Path, engagement_file, timestamp: str) -> str | None:
    attachments_source_dirs = [
        uploads_root / "attachments" / f"file_{engagement_file.id}",
        uploads_root / "supporting_documents" / f"file_{engagement_file.id}",
        uploads_root / "supporting_docs" / f"file_{engagement_file.id}",
    ]
    attachment_files: list[Path] = []
    for source_dir in attachments_source_dirs:
        if source_dir.exists() and source_dir.is_dir():
            attachment_files.extend([item for item in source_dir.rglob("*") if item.is_file()])
    if not attachment_files:
        return None
    supporting_archive_path = attachments_archive_dir / f"{engagement_file.public_code or build_public_code('FIL', engagement_file.id)}_{timestamp}_supporting_docs.zip"
    with zipfile.ZipFile(supporting_archive_path, "w", compression=zipfile.ZIP_DEFLATED) as archive_handle:
        for source_file in attachment_files:
            for root_dir in attachments_source_dirs:
                if root_dir.exists() and root_dir in source_file.parents:
                    archive_handle.write(source_file, source_file.relative_to(root_dir))
                    break
    for source_dir in attachments_source_dirs:
        if source_dir.exists() and source_dir.is_dir():
            shutil.rmtree(source_dir, ignore_errors=True)
    return make_upload_relative(supporting_archive_path)


def purge_previous_versions(service, uploads_root: Path, current_version) -> list[dict[str, Any]]:
    purged_versions: list[dict[str, Any]] = []
    all_versions = list(service.list_trial_balance_versions(current_version.file_id))
    for version in all_versions:
        if version.id == current_version.id:
            continue
        stored_name = normalize_relative_upload_path(version.stored_filename)
        if stored_name:
            previous_path = resolve_existing_upload_path(stored_name, search_roots=[uploads_root / "trial_balances", uploads_root / "archives"])
            if previous_path.exists() and previous_path.is_file():
                try:
                    previous_path.unlink()
                except OSError:
                    pass
        purged_versions.append({"id": version.id, "public_code": version.public_code, "version_number": version.version_number, "original_name": version.original_name, "stored_name": version.stored_filename})
        service.repository.session.delete(version)
    return all_versions, purged_versions


def write_manifest(uploads_root: Path, archive_root: Path, engagement_file, current_version, current_public_code: str, compressed_relative: str, final_json_path: Path, supporting_archive_relative: str | None, purged_versions: list[dict[str, Any]], timestamp: str) -> Path:
    manifest_name = f"{engagement_file.public_code or build_public_code('FIL', engagement_file.id)}_{timestamp}_archive_manifest.json"
    manifest_path = archive_root / manifest_name
    manifest_payload = {
        "archived_at": datetime.utcnow().isoformat(),
        "file": {
            "id": engagement_file.id,
            "public_code": engagement_file.public_code,
            "client_name": engagement_file.client_name,
            "file_status_before_archive": engagement_file.file_status,
        },
        "current_version": {
            "id": current_version.id,
            "public_code": current_public_code,
            "version_number": current_version.version_number,
            "original_name": current_version.original_name,
            "compressed_stored_name": compressed_relative,
            "final_json_name": make_upload_relative(final_json_path),
        },
        "supporting_archive_name": supporting_archive_relative,
        "purged_versions": purged_versions,
        "retention_policy": {
            "strategy": "retain_only_latest_trial_balance_version_after_file_close",
            "final_version_saved_as": ["normalized_json", "compressed_original"],
            "supporting_documents_strategy": "zip_archive_if_present",
        },
    }
    manifest_path.write_text(json.dumps(manifest_payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest_path
