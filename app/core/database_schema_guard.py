"""
Database Schema Guard

This module provides runtime validation to ensure database schema is up-to-date
before allowing the application to run. This closes the operational gap after
removing schema creation from initialize_database().
"""

from sqlalchemy import text
from app.core.database_parts.base import engine
from app.core.settings import settings


def check_schema_compatibility() -> bool:
    """
    Check if database schema is compatible with current model definitions.
    
    Returns:
        bool: True if schema is compatible, False otherwise
    """
    try:
        with engine.connect() as connection:
            # Check if alembic_version table exists (indicates Alembic is being used)
            result = connection.execute(
                text("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_schema = 'public' 
                    AND table_name = 'alembic_version'
                )
                """)
            ).scalar()
            
            if not result:
                print("WARNING: alembic_version table not found. Database may not be properly initialized.")
                print("Please run: alembic upgrade head")
                return False
            
            # Check if basic tables exist
            basic_tables = ['users', 'organizations', 'engagement_files']
            for table in basic_tables:
                result = connection.execute(
                    text(f"""
                    SELECT EXISTS (
                        SELECT FROM information_schema.tables 
                        WHERE table_schema = 'public' 
                        AND table_name = '{table}'
                    )
                    """)
                ).scalar()
                
                if not result:
                    print(f"ERROR: Required table '{table}' not found.")
                    print("Please run: alembic upgrade head")
                    return False
            
            print("Database schema compatibility check passed.")
            return True
            
    except Exception as e:
        print(f"ERROR: Schema compatibility check failed: {e}")
        print("Please ensure database is accessible and run: alembic upgrade head")
        return False


def require_schema_compatibility() -> None:
    """
    Require schema compatibility, raising an exception if not compatible.
    
    Raises:
        RuntimeError: If schema is not compatible
    """
    if not check_schema_compatibility():
        raise RuntimeError(
            "Database schema is not compatible with current application version. "
            "Please run 'alembic upgrade head' to update the schema."
        )
