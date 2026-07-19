from __future__ import annotations

from sqlalchemy import text

from app.core.database_parts.base import Base, engine
from app.core.database_parts.initialization_parts import (
    normalize_storage_paths,
    prepare_storage_directories,
    update_default_values,
)

def initialize_database() -> None:
    """
    Initialize database with data and seeds.
    
    ARCHITECTURAL DECISION: Alembic is now the single source of truth for schema.
    This function no longer handles schema creation/evolution.
    
    Responsibilities:
    1. Schema management - DELEGATED TO ALEMBIC MIGRATIONS
    2. Folder preparation - initialization_parts.folder_preparation
    3. Default values - initialization_parts.default_values
    4. Path normalization - initialization_parts.storage_path_normalization
    5. Seed data - seeds module
    
    IMPORTANT: Schema creation and evolution are now handled exclusively by Alembic.
    Run 'alembic upgrade head' to create/update schema.
    
    NOTE: Models are imported by Alembic env.py, not here to avoid circular imports.
    """

    # 1. Prepare storage directories (delegated to specialized module)
    prepare_storage_directories()

    # 2. Apply non-schema database changes through database connection
    with engine.connect() as connection:
        # Update default values (delegated to specialized module)
        update_default_values(connection)
        
        # Normalize storage paths (delegated to specialized module)
        normalize_storage_paths(connection)
        
        # Commit all changes
        connection.execute(text('SELECT 1'))
        connection.commit()

    # 4. Import and run seed functions (unchanged - already well-structured)
    from .seeds import (
        seed_access_control,
        seed_classification_paths,
        seed_organization_foundation,
        seed_prefix_registry,
        backfill_public_codes,
        backfill_classification_english_labels,
        backfill_classification_memory_path_ids,
    )
    
    seed_access_control()
    seed_classification_paths()
    seed_organization_foundation()
    seed_prefix_registry()
    backfill_public_codes()
    backfill_classification_english_labels()
    backfill_classification_memory_path_ids()
