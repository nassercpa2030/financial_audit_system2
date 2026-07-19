"""
Default values update utility for database initialization.

Responsibility: Update default values for database columns.
This module handles only default value updates, nothing else.
"""

from sqlalchemy import text


def update_default_values(connection) -> None:
    """Update default values for engagement_files and related tables.
    
    Ensures that critical columns have proper default values.
    This function only handles default value updates, doesn't create schemas
    or handle other database operations.
    
    Args:
        connection: Database connection to use for updates
    """
    # Update default values for engagement_files
    connection.execute(text("UPDATE engagement_files SET country_code = COALESCE(country_code, 'SA')"))
    connection.execute(text("UPDATE engagement_files SET reporting_framework = COALESCE(reporting_framework, 'SOCPA_IFRS')"))
    connection.execute(text("UPDATE engagement_files SET tax_profile = COALESCE(tax_profile, 'zakat')"))
    connection.execute(text("UPDATE engagement_files SET retained_earnings_method = COALESCE(retained_earnings_method, 'after_zakat_direct')"))
    connection.execute(text("UPDATE engagement_files SET zakat_period_mode = COALESCE(zakat_period_mode, 'normal')"))
    connection.execute(text("UPDATE engagement_files SET external_sync_status = COALESCE(external_sync_status, 'draft')"))
    connection.execute(text("UPDATE engagement_files SET progress_percent = COALESCE(progress_percent, 0)"))
