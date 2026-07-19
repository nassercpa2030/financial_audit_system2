from logging.config import fileConfig

from sqlalchemy import engine_from_config
from sqlalchemy import pool

from alembic import context

from app.core.settings import settings
from app.core.database_parts.base import Base

# Import all models to ensure they're available for autogenerate
from app.models.organization import Organization, OrganizationSubscription, SubscriptionPlan
from app.models.access_control import AuditTeam, Permission, Role, User
from app.models.engagement_file import EngagementFile
from app.models.client import Client
from app.models.trial_balance_version import TrialBalanceVersion
from app.models.classification_memory import ClassificationMemory
from app.models.classification_schema import ClassificationPath
from app.models.standardized_account_memory import StandardizedAccountMemory
from app.models.system_registry import CodePrefixRegistry, TechnicalChangeLog
from app.models.audit_log import AuditEvent
from app.models.company_identity import CompanyIdentity
from app.models.company_role_extensions import CompanyRoleExtension, UserCompanyRoleExtension
from app.models.file_workflow import FileWorkflowState, FileWorkflowTransition, FileAssignment, FileContext
from app.models.processing_core import FileImport, ImportValidation, PriorYearLink, ClassificationMapping, ProcessingReadiness
from app.models.quality_system import QualityCycle, QualityNote, QualityResponse, FileSnapshot, ReportTraceability
from app.models.reporting_system import ReportAssembly, DynamicNote, ExportJob, CompositePackage, PackageExportJob

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config

# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# add your model's MetaData object here
# for 'autogenerate' support
target_metadata = Base.metadata

# other values from the config, defined by the needs of env.py,
# can be acquired:
# my_important_option = config.get_main_option("my_important_option")
# ... etc.


def get_database_url():
    """Get database URL from settings, ensuring it's available for migrations."""
    return settings.DATABASE_URL


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    url = get_database_url()
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    # Override the sqlalchemy.url in the config with our settings
    configuration = config.get_section(config.config_ini_section)
    configuration["sqlalchemy.url"] = get_database_url()
    
    connectable = engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
