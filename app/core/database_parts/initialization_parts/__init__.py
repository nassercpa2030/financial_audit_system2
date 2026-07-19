"""
Initialization parts module.

Separated responsibilities for database initialization.
Each module has a single, clear responsibility.
"""

from .base import get_primary_key_column
from .default_values import update_default_values
from .folder_preparation import prepare_storage_directories
from .storage_path_normalization import normalize_storage_paths

__all__ = [
    "get_primary_key_column",
    "update_default_values", 
    "prepare_storage_directories",
    "normalize_storage_paths",
]
