"""
Storage path normalization utility for database initialization.

Responsibility: Normalize and update storage paths in database records.
This module handles only path normalization, nothing else.
"""

from sqlalchemy import text
from sqlalchemy.engine import Engine

from app.core.storage_paths import normalize_relative_upload_path

from .base import get_primary_key_column


def normalize_storage_paths(connection: Engine) -> None:
    """Normalize storage paths in database records using database-agnostic approach.
    
    Updates storage-related columns to ensure consistent path formatting.
    This function only handles path normalization, doesn't create directories
    or handle other database operations.
    
    Args:
        connection: Database connection to use for updates
    """
    storage_columns = {
        'engagement_files': [
            'trial_balance_stored_name',
            'trial_balance_archive_manifest_name',
            'trial_balance_final_json_name',
            'trial_balance_supporting_archive_name',
            'trial_balance_standardized_excel_name',
        ],
        'trial_balance_versions': [
            'stored_filename',
        ],
    }
    
    for table_name, columns in storage_columns.items():
        for column_name in columns:
            pk_column = get_primary_key_column(table_name)
            
            # PostgreSQL query
            query = text(f"SELECT {pk_column}, {column_name} FROM {table_name} WHERE {column_name} IS NOT NULL AND TRIM({column_name}) != ''")
            
            rows = connection.execute(query)
            for pk_value, current_value in rows:
                normalized_value = normalize_relative_upload_path(current_value)
                if normalized_value and normalized_value != current_value:
                    update_query = text(f"UPDATE {table_name} SET {column_name} = :value WHERE {pk_column} = :pk_id")
                    
                    connection.execute(
                        update_query,
                        {"value": normalized_value, "pk_id": pk_value},
                    )
