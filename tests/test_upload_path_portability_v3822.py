from __future__ import annotations

from pathlib import Path

from app.core import storage_paths


def test_normalize_relative_upload_path_converts_windows_separators() -> None:
    assert storage_paths.normalize_relative_upload_path(r"trial_balances\file_1\tb.xlsx") == "trial_balances/file_1/tb.xlsx"


def test_resolve_existing_upload_path_finds_windows_style_reference(tmp_path, monkeypatch) -> None:
    uploads_root = tmp_path / "uploads"
    target_dir = uploads_root / "trial_balances" / "file_1"
    target_dir.mkdir(parents=True)
    target_file = target_dir / "tb.xlsx"
    target_file.write_text("x", encoding="utf-8")

    monkeypatch.setattr(storage_paths.settings, "UPLOADS_DIR", str(uploads_root))

    resolved = storage_paths.resolve_existing_upload_path(r"trial_balances\file_1\tb.xlsx")

    assert resolved == target_file
    assert resolved.exists()
