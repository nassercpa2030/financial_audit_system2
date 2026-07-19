"""Processing and Quality Tables - Core Functionality

This migration creates the processing core and quality system tables
that are missing from the current schema but defined in the models.

Revision ID: 004_processing_quality
Revises: 003_schema_alignment
Create Date: 2026-04-16 12:05:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '004_processing_quality'
down_revision: Union[str, None] = '003_schema_alignment'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Create processing core tables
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
    op.create_index(op.f('ix_prior_year_links_prior_file_id'), 'prior_year_links', ['prior_file_id'], unique=False)
    op.create_index(op.f('ix_prior_year_links_linked_by_user_id'), 'prior_year_links', ['linked_by_user_id'], unique=False)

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
    op.create_index(op.f('ix_classification_mappings_override_by_user_id'), 'classification_mappings', ['override_by_user_id'], unique=False)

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

    # 2. Create quality system tables
    op.create_table('quality_cycles',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('file_id', sa.Integer(), nullable=False),
        sa.Column('cycle_number', sa.Integer(), nullable=False),
        sa.Column('cycle_type', sa.String(length=50), nullable=False),
        sa.Column('cycle_status', sa.String(length=50), nullable=False),
        sa.Column('required_reviewers', sa.Integer(), nullable=False),
        sa.Column('auto_close_on_approval', sa.Boolean(), nullable=False),
        sa.Column('total_notes', sa.Integer(), nullable=False),
        sa.Column('open_notes', sa.Integer(), nullable=False),
        sa.Column('resolved_notes', sa.Integer(), nullable=False),
        sa.Column('quality_score', sa.Integer(), nullable=True),
        sa.Column('quality_assessment', sa.Text(), nullable=True),
        sa.Column('initiated_by_user_id', sa.Integer(), nullable=False),
        sa.Column('completed_by_user_id', sa.Integer(), nullable=True),
        sa.Column('initiated_at', sa.DateTime(), nullable=False),
        sa.Column('started_at', sa.DateTime(), nullable=True),
        sa.Column('completed_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['completed_by_user_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['file_id'], ['engagement_files.id'], ),
        sa.ForeignKeyConstraint(['initiated_by_user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('file_id', 'cycle_number', name='uq_quality_cycles_file_cycle')
    )
    op.create_index(op.f('ix_quality_cycles_file_id'), 'quality_cycles', ['file_id'], unique=False)
    op.create_index(op.f('ix_quality_cycles_initiated_by_user_id'), 'quality_cycles', ['initiated_by_user_id'], unique=False)
    op.create_index(op.f('ix_quality_cycles_completed_by_user_id'), 'quality_cycles', ['completed_by_user_id'], unique=False)

    op.create_table('quality_notes',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('quality_cycle_id', sa.Integer(), nullable=False),
        sa.Column('note_number', sa.Integer(), nullable=False),
        sa.Column('note_type', sa.String(length=50), nullable=False),
        sa.Column('note_category', sa.String(length=50), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('impact_assessment', sa.Text(), nullable=True),
        sa.Column('recommendation', sa.Text(), nullable=True),
        sa.Column('note_status', sa.String(length=50), nullable=False),
        sa.Column('priority', sa.String(length=20), nullable=False),
        sa.Column('severity', sa.String(length=20), nullable=False),
        sa.Column('affected_accounts', sa.Text(), nullable=True),
        sa.Column('financial_statement_impact', sa.Text(), nullable=True),
        sa.Column('created_by_user_id', sa.Integer(), nullable=False),
        sa.Column('assigned_to_user_id', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('assigned_at', sa.DateTime(), nullable=True),
        sa.Column('due_date', sa.DateTime(), nullable=True),
        sa.Column('resolved_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['assigned_to_user_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['created_by_user_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['quality_cycle_id'], ['quality_cycles.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_quality_notes_quality_cycle_id'), 'quality_notes', ['quality_cycle_id'], unique=False)
    op.create_index(op.f('ix_quality_notes_created_by_user_id'), 'quality_notes', ['created_by_user_id'], unique=False)
    op.create_index(op.f('ix_quality_notes_assigned_to_user_id'), 'quality_notes', ['assigned_to_user_id'], unique=False)

    op.create_table('quality_responses',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('quality_note_id', sa.Integer(), nullable=False),
        sa.Column('response_type', sa.String(length=50), nullable=False),
        sa.Column('response_status', sa.String(length=50), nullable=False),
        sa.Column('response_text', sa.Text(), nullable=False),
        sa.Column('action_taken', sa.Text(), nullable=True),
        sa.Column('action_evidence', sa.Text(), nullable=True),
        sa.Column('reviewer_assessment', sa.Text(), nullable=True),
        sa.Column('reviewer_decision', sa.String(length=50), nullable=True),
        sa.Column('responded_by_user_id', sa.Integer(), nullable=False),
        sa.Column('reviewed_by_user_id', sa.Integer(), nullable=True),
        sa.Column('responded_at', sa.DateTime(), nullable=False),
        sa.Column('reviewed_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['quality_note_id'], ['quality_notes.id'], ),
        sa.ForeignKeyConstraint(['responded_by_user_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['reviewed_by_user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_quality_responses_quality_note_id'), 'quality_responses', ['quality_note_id'], unique=False)
    op.create_index(op.f('ix_quality_responses_responded_by_user_id'), 'quality_responses', ['responded_by_user_id'], unique=False)
    op.create_index(op.f('ix_quality_responses_reviewed_by_user_id'), 'quality_responses', ['reviewed_by_user_id'], unique=False)

    op.create_table('file_snapshots',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('file_id', sa.Integer(), nullable=False),
        sa.Column('snapshot_type', sa.String(length=50), nullable=False),
        sa.Column('snapshot_reason', sa.String(length=100), nullable=False),
        sa.Column('data_hash', sa.String(length=64), nullable=False),
        sa.Column('record_count', sa.Integer(), nullable=False),
        sa.Column('snapshot_metadata', sa.Text(), nullable=True),
        sa.Column('snapshot_summary', sa.Text(), nullable=True),
        sa.Column('storage_path', sa.String(length=500), nullable=True),
        sa.Column('storage_size', sa.Integer(), nullable=True),
        sa.Column('created_by_user_id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('is_archived', sa.Boolean(), nullable=False),
        sa.ForeignKeyConstraint(['created_by_user_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['file_id'], ['engagement_files.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('file_id', 'snapshot_type', 'created_at', name='uq_file_snapshots_file_type_time')
    )
    op.create_index(op.f('ix_file_snapshots_file_id'), 'file_snapshots', ['file_id'], unique=False)
    op.create_index(op.f('ix_file_snapshots_created_by_user_id'), 'file_snapshots', ['created_by_user_id'], unique=False)


def downgrade() -> None:
    # Drop tables in reverse order
    op.drop_table('file_snapshots')
    op.drop_table('quality_responses')
    op.drop_table('quality_notes')
    op.drop_table('quality_cycles')
    op.drop_table('processing_readiness')
    op.drop_table('classification_mappings')
    op.drop_table('prior_year_links')
    op.drop_table('import_validations')
    op.drop_table('file_imports')
