"""
Folder preparation utility for database initialization.

Responsibility: Create and organize required directories for file storage.
This module handles only folder structure creation, nothing else.
"""

from pathlib import Path

from app.core.settings import settings


def prepare_storage_directories() -> None:
    """Create required storage directories if they don't exist.
    
    Creates the main uploads directory and required subdirectories:
    - uploads/
    - uploads/trial_balances/
    - uploads/archives/
    - uploads/restored/
    
    This function only creates directories, it doesn't handle any file operations
    or database operations.
    """
    uploads_dir = Path(settings.UPLOADS_DIR)
    uploads_dir.mkdir(parents=True, exist_ok=True)
    (uploads_dir / 'trial_balances').mkdir(parents=True, exist_ok=True)
    (uploads_dir / 'archives').mkdir(parents=True, exist_ok=True)
    (uploads_dir / 'restored').mkdir(parents=True, exist_ok=True)
