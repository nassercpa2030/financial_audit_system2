"""
Base utilities for initialization parts.

Responsibility: Shared utilities used across initialization modules.
This module contains only common helper functions.
"""

from sqlalchemy import text


def get_primary_key_column(table_name: str) -> str:
    """Get primary key column name for a table with proper validation.
    
    Uses SQLAlchemy introspection to find the actual primary key column.
    Falls back to 'id' only if introspection fails.
    
    Args:
        table_name: Name of the table to introspect
        
    Returns:
        Primary key column name
    """
    try:
        from ..base import Base
        
        # Use SQLAlchemy metadata to find the actual primary key
        table = Base.metadata.tables.get(table_name)
        if table and table.primary_key.columns:
            # Return the first primary key column name
            return list(table.primary_key.columns)[0].name
    except Exception as e:
        # Log the error but continue with fallback
        print(f"Warning: Could not introspect primary key for {table_name}: {e}")
    
    # Safe fallback to 'id' (most tables use this)
    return 'id'
