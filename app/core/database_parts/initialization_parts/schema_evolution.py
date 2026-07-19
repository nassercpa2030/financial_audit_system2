"""
Schema evolution utility for database initialization.

DEPRECATED MODULE - This module is now disabled.
Schema management is handled exclusively by Alembic migrations.
This function is kept for backward compatibility but does nothing.
"""

def apply_legacy_schema_changes(connection) -> None:
    """
    DEPRECATED: Schema changes are now handled by Alembic migrations.
    This function is disabled and does nothing.
    
    ARCHITECTURAL CHANGE: All schema evolution has been moved to Alembic.
    Run 'alembic upgrade head' to apply schema changes.
    
    Args:
        connection: Database connection (unused - kept for compatibility)
    """
    # No-op - schema changes are now handled by Alembic
    pass
