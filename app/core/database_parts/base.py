from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.core.settings import settings


def get_engine_args(database_url: str) -> dict:
    """Get PostgreSQL engine arguments with optimized pooling for production and multi-company scaling."""
    from app.core.settings import settings
    
    # Base pooling configuration
    pool_args = {
        "pool_pre_ping": True,
        "pool_recycle": 300,
        "pool_size": 5,
        "max_overflow": 10,
        "pool_timeout": 30,
        "echo": False,  # Set to True for SQL debugging in development
    }
    
    # Production-optimized pooling
    if settings.APP_ENV == 'production':
        pool_args.update({
            "pool_size": 10,  # Larger base pool for production
            "max_overflow": 20,  # Higher overflow capacity
            "pool_timeout": 20,  # Faster timeout for production
            "pool_recycle": 3600,  # Recycle connections every hour
        })
    
    # Multi-company scaling optimizations
    if settings.APP_ENV in ['production', 'staging']:
        # Additional optimizations for multi-tenant scenarios
        pool_args.update({
            "pool_size": pool_args.get("pool_size", 5) + 5,  # Extra capacity for multi-company
            "max_overflow": pool_args.get("max_overflow", 10) + 10,  # Higher overflow for scaling
            "pool_recycle": 1800,  # More frequent recycling for multi-tenant
        })
    
    return pool_args


engine = create_engine(
    settings.DATABASE_URL,
    **get_engine_args(settings.DATABASE_URL)
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()
