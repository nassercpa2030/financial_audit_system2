from __future__ import annotations

from pathlib import Path, PurePosixPath
from typing import Iterable

from app.core.settings import settings


def normalize_relative_upload_path(value: str | Path | None) -> str | None:
    if value is None:
        return None
    raw = str(value).strip()
    if not raw:
        return None
    raw = raw.replace('\\', '/')
    parts: list[str] = []
    for part in PurePosixPath(raw).parts:
        cleaned = str(part).strip()
        if not cleaned or cleaned in {'.', '/'}:
            continue
        if cleaned == '..':
            continue
        parts.append(cleaned)
    if not parts:
        return None
    return '/'.join(parts)


def uploads_root() -> Path:
    return Path(settings.UPLOADS_DIR)


def build_upload_path(relative_path: str | Path | None) -> Path | None:
    normalized = normalize_relative_upload_path(relative_path)
    if not normalized:
        return None
    return uploads_root().joinpath(*PurePosixPath(normalized).parts)


def make_upload_relative(path: Path | str) -> str:
    candidate = Path(path)
    try:
        relative = candidate.relative_to(uploads_root())
    except Exception:
        return normalize_relative_upload_path(candidate) or candidate.as_posix()
    return normalize_relative_upload_path(relative) or relative.as_posix()


def resolve_existing_upload_path(
    relative_path: str | Path | None,
    *,
    search_roots: Iterable[Path] | None = None,
) -> Path | None:
    candidate = build_upload_path(relative_path)
    if candidate is not None and candidate.exists():
        return candidate

    normalized = normalize_relative_upload_path(relative_path)
    if not normalized:
        return None

    basename = PurePosixPath(normalized).name
    if not basename:
        return None

    roots = list(search_roots or [])
    if candidate is not None:
        roots.extend([
            candidate.parent,
            uploads_root() / 'trial_balances',
            uploads_root() / 'archives',
            uploads_root() / 'restored',
        ])

    seen: set[str] = set()
    for root in roots:
        root_path = Path(root)
        key = str(root_path)
        if key in seen or not root_path.exists() or not root_path.is_dir():
            continue
        seen.add(key)
        direct = root_path / basename
        if direct.exists():
            return direct
        try:
            for found in root_path.rglob(basename):
                if found.is_file():
                    return found
        except OSError:
            continue
    return candidate
