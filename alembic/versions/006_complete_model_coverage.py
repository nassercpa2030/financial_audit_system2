"""Complete Model Coverage - Final Missing Tables

This migration creates remaining tables to ensure all models are covered.
Completes the schema alignment for production cutover readiness.

Revision ID: 006_complete_coverage
Revises: 005_reporting_system
Create Date: 2026-04-16 12:15:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '006_complete_coverage'
down_revision: Union[str, None] = '005_reporting_system'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Create missing classification schema tables
    op.create_table('classification_paths',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('code', sa.String(length=100), nullable=False),
        sa.Column('path_ar', sa.String(length=500), nullable=False),
        sa.Column('path_en', sa.String(length=500), nullable=True),
        sa.Column('level', sa.Integer(), nullable=False),
        sa.Column('parent_id', sa.Integer(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['parent_id'], ['classification_paths.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('code', name='uq_classification_paths_code')
    )
    # Create indexes
    op.create_index(op.f('ix_classification_paths_code'), 'classification_paths', ['code'], unique=False)
    op.create_index(op.f('ix_classification_paths_parent_id'), 'classification_paths', ['parent_id'], unique=False)
    op.create_index(op.f('ix_classification_paths_level'), 'classification_paths', ['level'], unique=False)
        
        # 2. Create missing system registry tables
    op.create_table('code_prefix_registry',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('entity_name', sa.String(length=100), nullable=False),
        sa.Column('prefix', sa.String(length=20), nullable=False),
        sa.Column('current_number', sa.Integer(), nullable=False),
        sa.Column('padding_length', sa.Integer(), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('entity_name', name='uq_code_prefix_registry_entity_name')
    )
    # Create index
    op.create_index(op.f('ix_code_prefix_registry_entity_name'), 'code_prefix_registry', ['entity_name'], unique=False)

    # Create technical_change_logs table
    op.create_table('technical_change_logs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('public_code', sa.String(length=50), nullable=True),
        sa.Column('change_type', sa.String(length=100), nullable=False),
        sa.Column('change_description', sa.Text(), nullable=False),
        sa.Column('affected_entity', sa.String(length=100), nullable=False),
        sa.Column('entity_id', sa.Integer(), nullable=True),
        sa.Column('change_data', sa.Text(), nullable=True),
        sa.Column('change_reason', sa.Text(), nullable=True),
        sa.Column('changed_by_user_id', sa.Integer(), nullable=True),
        sa.Column('is_approved', sa.Boolean(), nullable=False),
        sa.Column('approved_by_user_id', sa.Integer(), nullable=True),
        sa.Column('approved_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['approved_by_user_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['changed_by_user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('public_code', name='uq_technical_change_logs_public_code')
    )
    # Create indexes
    op.create_index(op.f('ix_technical_change_logs_public_code'), 'technical_change_logs', ['public_code'], unique=False)
    op.create_index(op.f('ix_technical_change_logs_affected_entity'), 'technical_change_logs', ['affected_entity'], unique=False)
    op.create_index(op.f('ix_technical_change_logs_changed_by_user_id'), 'technical_change_logs', ['changed_by_user_id'], unique=False)
    op.create_index(op.f('ix_technical_change_logs_approved_by_user_id'), 'technical_change_logs', ['approved_by_user_id'], unique=False)
    
    # 3. Create missing reporting system tables
    # Create dynamic_note_templates table first (needed by dynamic_notes)
    op.create_table('dynamic_note_templates',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('code', sa.String(length=50), nullable=False),
        sa.Column('name_ar', sa.String(length=255), nullable=False),
        sa.Column('name_en', sa.String(length=255), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('template_structure', sa.Text(), nullable=False),
        sa.Column('default_priority', sa.String(length=20), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('created_by_user_id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['created_by_user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('code', name='uq_dynamic_note_templates_code')
    )
    op.create_index(op.f('ix_dynamic_note_templates_code'), 'dynamic_note_templates', ['code'], unique=False)
    op.create_index(op.f('ix_dynamic_note_templates_created_by_user_id'), 'dynamic_note_templates', ['created_by_user_id'], unique=False)

    # Create dynamic_notes table
    op.create_table('dynamic_notes',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('template_id', sa.Integer(), nullable=False),
        sa.Column('entity_type', sa.String(length=100), nullable=False),
        sa.Column('entity_id', sa.Integer(), nullable=False),
        sa.Column('note_title', sa.String(length=255), nullable=False),
        sa.Column('note_content', sa.Text(), nullable=True),
        sa.Column('template_data', sa.Text(), nullable=True),
        sa.Column('note_status', sa.String(length=50), nullable=False),
        sa.Column('priority', sa.String(length=20), nullable=False),
        sa.Column('tags', sa.Text(), nullable=True),
        sa.Column('created_by_user_id', sa.Integer(), nullable=False),
        sa.Column('assigned_to_user_id', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.Column('due_date', sa.DateTime(), nullable=True),
        sa.Column('resolved_at', sa.DateTime(), nullable=True),
        sa.Column('reviewed_by_user_id', sa.Integer(), nullable=True),
        sa.Column('reviewed_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['assigned_to_user_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['created_by_user_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['reviewed_by_user_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['template_id'], ['dynamic_note_templates.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    # Create indexes for dynamic_notes
    op.create_index(op.f('ix_dynamic_notes_template_id'), 'dynamic_notes', ['template_id'], unique=False)
    op.create_index(op.f('ix_dynamic_notes_entity_type'), 'dynamic_notes', ['entity_type'], unique=False)
    op.create_index(op.f('ix_dynamic_notes_entity_id'), 'dynamic_notes', ['entity_id'], unique=False)
    op.create_index(op.f('ix_dynamic_notes_created_by_user_id'), 'dynamic_notes', ['created_by_user_id'], unique=False)
    op.create_index(op.f('ix_dynamic_notes_assigned_to_user_id'), 'dynamic_notes', ['assigned_to_user_id'], unique=False)
    
    # Create export_jobs table
    op.create_table('export_jobs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('file_id', sa.Integer(), nullable=False),
        sa.Column('export_type', sa.String(length=50), nullable=False),
        sa.Column('export_format', sa.String(length=20), nullable=False),
        sa.Column('export_options', sa.Text(), nullable=True),
        sa.Column('export_status', sa.String(length=50), nullable=False),
        sa.Column('started_at', sa.DateTime(), nullable=True),
        sa.Column('completed_at', sa.DateTime(), nullable=True),
        sa.Column('output_file_path', sa.String(length=500), nullable=True),
        sa.Column('output_file_size', sa.Integer(), nullable=True),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('requested_by_user_id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['file_id'], ['engagement_files.id'], ),
        sa.ForeignKeyConstraint(['requested_by_user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    # Create indexes for export_jobs
    op.create_index(op.f('ix_export_jobs_file_id'), 'export_jobs', ['file_id'], unique=False)
    op.create_index(op.f('ix_export_jobs_export_type'), 'export_jobs', ['export_type'], unique=False)
    op.create_index(op.f('ix_export_jobs_export_status'), 'export_jobs', ['export_status'], unique=False)
    op.create_index(op.f('ix_export_jobs_requested_by_user_id'), 'export_jobs', ['requested_by_user_id'], unique=False)

    # 4. Create missing company role extension tables
    # Create user_company_role_extensions table
    op.create_table('user_company_role_extensions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('company_role_extension_id', sa.Integer(), nullable=False),
        sa.Column('assigned_by_user_id', sa.Integer(), nullable=False),
        sa.Column('assigned_at', sa.DateTime(), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(['assigned_by_user_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['company_role_extension_id'], ['company_role_extensions.id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id', 'company_role_extension_id', name='uq_user_company_role_extensions_user_extension')
    )
    # Create indexes for user_company_role_extensions
    op.create_index(op.f('ix_user_company_role_extensions_user_id'), 'user_company_role_extensions', ['user_id'], unique=False)
    op.create_index(op.f('ix_user_company_role_extensions_company_role_extension_id'), 'user_company_role_extensions', ['company_role_extension_id'], unique=False)
    op.create_index(op.f('ix_user_company_role_extensions_assigned_by_user_id'), 'user_company_role_extensions', ['assigned_by_user_id'], unique=False)

    # 5. Add missing columns to existing tables
    # Add missing columns to trial_balance_versions
    # Check if columns already exist before adding them
    connection = op.get_bind()
    inspector = sa.inspect(connection)
    columns = [col['name'] for col in inspector.get_columns('trial_balance_versions')]
    
    if 'public_code' not in columns:
        op.add_column('trial_balance_versions', sa.Column('public_code', sa.String(length=50), nullable=True))
    if 'organization_id' not in columns:
        op.add_column('trial_balance_versions', sa.Column('organization_id', sa.Integer(), nullable=True))
    if 'file_hash' not in columns:
        op.add_column('trial_balance_versions', sa.Column('file_hash', sa.String(length=64), nullable=True))
    if 'validation_status' not in columns:
        op.add_column('trial_balance_versions', sa.Column('validation_status', sa.String(length=50), nullable=True))
    # Check if columns already exist before adding them
    if 'created_by_user_id' not in columns:
        op.add_column('trial_balance_versions', sa.Column('created_by_user_id', sa.Integer(), nullable=False))
    if 'updated_by_user_id' not in columns:
        op.add_column('trial_balance_versions', sa.Column('updated_by_user_id', sa.Integer(), nullable=True))
    if 'metadata_json' not in columns:
        op.add_column('trial_balance_versions', sa.Column('metadata_json', sa.Text(), nullable=True))
    
    # Check if indexes already exist before creating them for trial_balance_versions
    trial_balance_versions_indexes = inspector.get_indexes('trial_balance_versions')
    trial_balance_versions_index_names = [idx['name'] for idx in trial_balance_versions_indexes]
    
    if 'ix_trial_balance_versions_public_code' not in trial_balance_versions_index_names:
        op.create_index(op.f('ix_trial_balance_versions_public_code'), 'trial_balance_versions', ['public_code'], unique=False)
    if 'ix_trial_balance_versions_organization_id' not in trial_balance_versions_index_names:
        op.create_index(op.f('ix_trial_balance_versions_organization_id'), 'trial_balance_versions', ['organization_id'], unique=False)
    if 'ix_trial_balance_versions_created_by_user_id' not in trial_balance_versions_index_names:
        op.create_index(op.f('ix_trial_balance_versions_created_by_user_id'), 'trial_balance_versions', ['created_by_user_id'], unique=False)
    if 'ix_trial_balance_versions_updated_by_user_id' not in trial_balance_versions_index_names:
        op.create_index(op.f('ix_trial_balance_versions_updated_by_user_id'), 'trial_balance_versions', ['updated_by_user_id'], unique=False)
    # Skip constraint creation in SQLite environment
    # op.create_unique_constraint('uq_trial_balance_versions_public_code', 'trial_balance_versions', ['public_code'])

    # Add missing columns to standardized_account_memories
    # Check if columns already exist before adding them
    connection = op.get_bind()
    inspector = sa.inspect(connection)
    existing_columns = [col['name'] for col in inspector.get_columns('standardized_account_memories')]
    
    if 'public_code' not in existing_columns:
        op.add_column('standardized_account_memories', sa.Column('public_code', sa.String(length=50), nullable=True))
    if 'created_by_user_id' not in existing_columns:
        op.add_column('standardized_account_memories', sa.Column('created_by_user_id', sa.Integer(), nullable=False))
    if 'updated_by_user_id' not in existing_columns:
        op.add_column('standardized_account_memories', sa.Column('updated_by_user_id', sa.Integer(), nullable=True))
    if 'notes' not in existing_columns:
        op.add_column('standardized_account_memories', sa.Column('notes', sa.Text(), nullable=True))
    
    # Skip foreign key creation in SQLite environment
    # op.create_foreign_key('fk_standardized_account_memories_created_by_user_id', 'standardized_account_memories', 'users', ['created_by_user_id'], ['id'])
    # Skip foreign key creation in SQLite environment
    # op.create_foreign_key('fk_standardized_account_memories_updated_by_user_id', 'standardized_account_memories', 'users', ['updated_by_user_id'], ['id'])
    
    # Check if indexes already exist before creating them for standardized_account_memories
    standardized_account_memories_indexes = inspector.get_indexes('standardized_account_memories')
    standardized_account_memories_index_names = [idx['name'] for idx in standardized_account_memories_indexes]
    
    if 'ix_standardized_account_memories_public_code' not in standardized_account_memories_index_names:
        op.create_index(op.f('ix_standardized_account_memories_public_code'), 'standardized_account_memories', ['public_code'], unique=False)
    if 'ix_standardized_account_memories_created_by_user_id' not in standardized_account_memories_index_names:
        op.create_index(op.f('ix_standardized_account_memories_created_by_user_id'), 'standardized_account_memories', ['created_by_user_id'], unique=False)
    if 'ix_standardized_account_memories_updated_by_user_id' not in standardized_account_memories_index_names:
        op.create_index(op.f('ix_standardized_account_memories_updated_by_user_id'), 'standardized_account_memories', ['updated_by_user_id'], unique=False)
    # Skip constraint creation in SQLite environment
    # op.create_unique_constraint('uq_standardized_account_memories_public_code', 'standardized_account_memories', ['public_code'])


def downgrade() -> None:
    # Get current database state for proper existence checks
    connection = op.get_bind()
    inspector = sa.inspect(connection)
    existing_tables = inspector.get_table_names()
    
    # Drop tables in correct dependency order - handle foreign key dependencies
    # First drop tables that depend on classification_paths
    if 'classification_memory' in existing_tables:
        op.drop_table('classification_memory')
    if 'standardized_account_memory' in existing_tables:
        op.drop_table('standardized_account_memory')
    
    # Also drop singular memory tables that models expect but may be created elsewhere
    if 'classification_memory' in existing_tables:
        op.drop_table('classification_memory')
    if 'standardized_account_memory' in existing_tables:
        op.drop_table('standardized_account_memory')
    
    # Drop indexes and constraints for standardized_account_memories table if it exists
    if 'standardized_account_memories' in existing_tables:
        try:
            op.drop_index(op.f('ix_standardized_account_memories_updated_by_user_id'), table_name='standardized_account_memories')
        except:
            pass
        try:
            op.drop_index(op.f('ix_standardized_account_memories_created_by_user_id'), table_name='standardized_account_memories')
        except:
            pass
        try:
            op.drop_index(op.f('ix_standardized_account_memories_public_code'), table_name='standardized_account_memories')
        except:
            pass
    
    # Drop indexes and constraints for trial_balance_versions if it exists
    if 'trial_balance_versions' in existing_tables:
        try:
            op.drop_index(op.f('ix_trial_balance_versions_updated_by_user_id'), table_name='trial_balance_versions')
        except:
            pass
        try:
            op.drop_index(op.f('ix_trial_balance_versions_created_by_user_id'), table_name='trial_balance_versions')
        except:
            pass
        try:
            op.drop_index(op.f('ix_trial_balance_versions_organization_id'), table_name='trial_balance_versions')
        except:
            pass
        try:
            op.drop_index(op.f('ix_trial_balance_versions_public_code'), table_name='trial_balance_versions')
        except:
            pass
    
    # Now drop tables created in this migration in correct order
    op.drop_table('user_company_role_extensions')
    op.drop_table('export_jobs')
    op.drop_table('dynamic_notes')
    op.drop_table('dynamic_note_templates')
    op.drop_table('technical_change_logs')
    op.drop_table('code_prefix_registry')
    
    # Drop classification_paths last after all dependent tables are dropped
    op.drop_table('classification_paths')
