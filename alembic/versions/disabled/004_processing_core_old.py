"""Processing Core - Layer 4

Revision ID: 004
Revises: 003
Create Date: 2026-04-09 10:15:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '004'
down_revision: Union[str, None] = '003'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create file_imports table
    op.create_table('file_imports',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('file_id', sa.Integer(), nullable=False),
        sa.Column('original_filename', sa.String(length=255), nullable=False),
        sa.Column('stored_filename', sa.String(length=255), nullable=False),
        sa.Column('file_size', sa.Integer(), nullable=False),
        sa.Column('file_type', sa.String(length=50), nullable=False),
        sa.Column('sheet_name', sa.String(length=255), nullable=True),
        sa.Column('header_row_index', sa.Integer(), nullable=False),
        sa.Column('import_status', sa.String(length=50), nullable=False),
        sa.Column('processing_started_at', sa.DateTime(), nullable=True),
        sa.Column('processing_completed_at', sa.DateTime(), nullable=True),
        sa.Column('total_rows', sa.Integer(), nullable=False),
        sa.Column('processed_rows', sa.Integer(), nullable=False),
        sa.Column('failed_rows', sa.Integer(), nullable=False),
        sa.Column('error_summary', sa.Text(), nullable=True),
        sa.Column('error_details', sa.Text(), nullable=True),
        sa.Column('uploaded_by_user_id', sa.Integer(), nullable=False),
        sa.Column('uploaded_at', sa.DateTime(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['file_id'], ['engagement_files.id'], ),
        sa.ForeignKeyConstraint(['uploaded_by_user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('file_id', name='uq_file_imports_file_id')
    )
    op.create_index(op.f('ix_file_imports_file_id'), 'file_imports', ['file_id'], unique=True)
    op.create_index(op.f('ix_file_imports_uploaded_by_user_id'), 'file_imports', ['uploaded_by_user_id'], unique=False)

    # Create import_validations table
    op.create_table('import_validations',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('file_import_id', sa.Integer(), nullable=False),
        sa.Column('validation_type', sa.String(length=50), nullable=False),
        sa.Column('validation_status', sa.String(length=50), nullable=False),
        sa.Column('rule_code', sa.String(length=100), nullable=False),
        sa.Column('rule_description', sa.String(length=255), nullable=False),
        sa.Column('validation_result', sa.String(length=50), nullable=False),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('affected_row_count', sa.Integer(), nullable=False),
        sa.Column('affected_rows', sa.Text(), nullable=True),
        sa.Column('validated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['file_import_id'], ['file_imports.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_import_validations_file_import_id'), 'import_validations', ['file_import_id'], unique=False)

    # Create prior_year_links table
    op.create_table('prior_year_links',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('current_file_id', sa.Integer(), nullable=False),
        sa.Column('prior_file_id', sa.Integer(), nullable=False),
        sa.Column('linkage_type', sa.String(length=50), nullable=False),
        sa.Column('linkage_status', sa.String(length=50), nullable=False),
        sa.Column('account_mapping_method', sa.String(length=50), nullable=False),
        sa.Column('mapping_confidence', sa.Integer(), nullable=True),
        sa.Column('linked_accounts_count', sa.Integer(), nullable=False),
        sa.Column('total_accounts_count', sa.Integer(), nullable=False),
        sa.Column('linked_by_user_id', sa.Integer(), nullable=False),
        sa.Column('linked_at', sa.DateTime(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['current_file_id'], ['engagement_files.id'], ),
        sa.ForeignKeyConstraint(['linked_by_user_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['prior_file_id'], ['engagement_files.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('current_file_id', 'prior_file_id', name='uq_prior_year_links_current_prior')
    )
    op.create_index(op.f('ix_prior_year_links_current_file_id'), 'prior_year_links', ['current_file_id'], unique=False)
    op.create_index(op.f('ix_prior_year_links_linked_by_user_id'), 'prior_year_links', ['linked_by_user_id'], unique=False)
    op.create_index(op.f('ix_prior_year_links_prior_file_id'), 'prior_year_links', ['prior_file_id'], unique=False)

    # Create classification_mappings table
    op.create_table('classification_mappings',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('file_id', sa.Integer(), nullable=False),
        sa.Column('account_code', sa.String(length=50), nullable=False),
        sa.Column('account_name', sa.String(length=255), nullable=False),
        sa.Column('classification_path', sa.String(length=500), nullable=False),
        sa.Column('classification_level', sa.String(length=50), nullable=False),
        sa.Column('classification_method', sa.String(length=50), nullable=False),
        sa.Column('confidence_score', sa.Integer(), nullable=True),
        sa.Column('rule_applied', sa.String(length=100), nullable=True),
        sa.Column('rule_description', sa.Text(), nullable=True),
        sa.Column('is_override', sa.Boolean(), nullable=False),
        sa.Column('original_classification', sa.String(length=500), nullable=True),
        sa.Column('override_reason', sa.Text(), nullable=True),
        sa.Column('classified_by_user_id', sa.Integer(), nullable=True),
        sa.Column('override_by_user_id', sa.Integer(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('classified_at', sa.DateTime(), nullable=False),
        sa.Column('overridden_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['classified_by_user_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['file_id'], ['engagement_files.id'], ),
        sa.ForeignKeyConstraint(['override_by_user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('file_id', 'account_code', name='uq_classification_mappings_file_account')
    )
    op.create_index(op.f('ix_classification_mappings_file_id'), 'classification_mappings', ['file_id'], unique=False)
    op.create_index(op.f('ix_classification_mappings_classified_by_user_id'), 'classification_mappings', ['classified_by_user_id'], unique=False)

    # Create processing_readiness table
    op.create_table('processing_readiness',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('file_id', sa.Integer(), nullable=False),
        sa.Column('overall_readiness', sa.String(length=50), nullable=False),
        sa.Column('import_ready', sa.Boolean(), nullable=False),
        sa.Column('validation_ready', sa.Boolean(), nullable=False),
        sa.Column('classification_ready', sa.Boolean(), nullable=False),
        sa.Column('prior_year_ready', sa.Boolean(), nullable=False),
        sa.Column('blocking_issues', sa.Text(), nullable=True),
        sa.Column('warning_issues', sa.Text(), nullable=True),
        sa.Column('total_accounts', sa.Integer(), nullable=False),
        sa.Column('classified_accounts', sa.Integer(), nullable=False),
        sa.Column('validation_errors', sa.Integer(), nullable=False),
        sa.Column('assessed_by_user_id', sa.Integer(), nullable=False),
        sa.Column('assessed_at', sa.DateTime(), nullable=False),
        sa.Column('ready_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['assessed_by_user_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['file_id'], ['engagement_files.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('file_id', name='uq_processing_readiness_file_id')
    )
    op.create_index(op.f('ix_processing_readiness_file_id'), 'processing_readiness', ['file_id'], unique=True)
    op.create_index(op.f('ix_processing_readiness_assessed_by_user_id'), 'processing_readiness', ['assessed_by_user_id'], unique=False)


def downgrade() -> None:
    # Drop processing_readiness table
    op.drop_table('processing_readiness')
    
    # Drop classification_mappings table
    op.drop_table('classification_mappings')
    
    # Drop prior_year_links table
    op.drop_table('prior_year_links')
    
    # Drop import_validations table
    op.drop_table('import_validations')
    
    # Drop file_imports table
    op.drop_table('file_imports')
