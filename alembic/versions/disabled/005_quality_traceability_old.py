"""Quality & Traceability - Layer 5

Revision ID: 005
Revises: 004
Create Date: 2026-04-09 10:30:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '005'
down_revision: Union[str, None] = '004'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create quality_cycles table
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

    # Create quality_notes table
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
    op.create_index(op.f('ix_quality_notes_assigned_to_user_id'), 'quality_notes', ['assigned_to_user_id'], unique=False)
    op.create_index(op.f('ix_quality_notes_created_by_user_id'), 'quality_notes', ['created_by_user_id'], unique=False)
    op.create_index(op.f('ix_quality_notes_quality_cycle_id'), 'quality_notes', ['quality_cycle_id'], unique=False)

    # Create quality_responses table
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

    # Create file_snapshots table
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
    op.create_index(op.f('ix_file_snapshots_created_by_user_id'), 'file_snapshots', ['created_by_user_id'], unique=False)
    op.create_index(op.f('ix_file_snapshots_file_id'), 'file_snapshots', ['file_id'], unique=False)

    # Create report_traceability table
    op.create_table('report_traceability',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('report_id', sa.Integer(), nullable=False),
        sa.Column('component_type', sa.String(length=50), nullable=False),
        sa.Column('component_id', sa.Integer(), nullable=False),
        sa.Column('trace_type', sa.String(length=50), nullable=False),
        sa.Column('trace_description', sa.String(length=255), nullable=False),
        sa.Column('impact_level', sa.String(length=20), nullable=False),
        sa.Column('page_reference', sa.String(length=100), nullable=True),
        sa.Column('is_verified', sa.Boolean(), nullable=False),
        sa.Column('verified_by_user_id', sa.Integer(), nullable=True),
        sa.Column('verified_at', sa.DateTime(), nullable=True),
        sa.Column('created_by_user_id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['created_by_user_id'], ['users.id'], ),
        # No FK constraint on component_id - polymorphic reference handled at application level
        # No FK constraint on report_id - will be added in later migration
        sa.ForeignKeyConstraint(['verified_by_user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('report_id', 'component_type', 'component_id', name='uq_report_traceability_report_component')
    )
    op.create_index(op.f('ix_report_traceability_created_by_user_id'), 'report_traceability', ['created_by_user_id'], unique=False)
    op.create_index(op.f('ix_report_traceability_report_id'), 'report_traceability', ['report_id'], unique=False)


def downgrade() -> None:
    # Drop report_traceability table
    op.drop_table('report_traceability')
    
    # Drop file_snapshots table
    op.drop_table('file_snapshots')
    
    # Drop quality_responses table
    op.drop_table('quality_responses')
    
    # Drop quality_notes table
    op.drop_table('quality_notes')
    
    # Drop quality_cycles table
    op.drop_table('quality_cycles')
