"""File Lifecycle Foundation - Layer 3

Revision ID: 003
Revises: 002
Create Date: 2026-04-09 10:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '003'
down_revision: Union[str, None] = '002'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create file_workflow_states table
    op.create_table('file_workflow_states',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('code', sa.String(length=50), nullable=False),
        sa.Column('name_ar', sa.String(length=100), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('phase', sa.String(length=50), nullable=False),
        sa.Column('order_index', sa.Integer(), nullable=False),
        sa.Column('allows_backtrack', sa.Boolean(), nullable=False),
        sa.Column('backtrack_to_states', sa.Text(), nullable=True),
        sa.Column('is_initial', sa.Boolean(), nullable=False),
        sa.Column('is_final', sa.Boolean(), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('required_role', sa.String(length=50), nullable=True),
        sa.Column('required_permission', sa.String(length=100), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('code', name='uq_file_workflow_states_code')
    )
    op.create_index(op.f('ix_file_workflow_states_code'), 'file_workflow_states', ['code'], unique=True)

    # Create file_workflow_transitions table
    op.create_table('file_workflow_transitions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('file_id', sa.Integer(), nullable=False),
        sa.Column('from_state_id', sa.Integer(), nullable=True),
        sa.Column('to_state_id', sa.Integer(), nullable=False),
        sa.Column('transition_reason', sa.Text(), nullable=True),
        sa.Column('transition_notes', sa.Text(), nullable=True),
        sa.Column('is_backtrack', sa.Boolean(), nullable=False),
        sa.Column('is_automatic', sa.Boolean(), nullable=False),
        sa.Column('triggered_by_user_id', sa.Integer(), nullable=False),
        sa.Column('approved_by_user_id', sa.Integer(), nullable=True),
        sa.Column('triggered_at', sa.DateTime(), nullable=False),
        sa.Column('completed_at', sa.DateTime(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.ForeignKeyConstraint(['file_id'], ['engagement_files.id'], ),
        sa.ForeignKeyConstraint(['from_state_id'], ['file_workflow_states.id'], ),
        sa.ForeignKeyConstraint(['to_state_id'], ['file_workflow_states.id'], ),
        sa.ForeignKeyConstraint(['triggered_by_user_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['approved_by_user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_file_workflow_transitions_file_id'), 'file_workflow_transitions', ['file_id'], unique=False)
    op.create_index(op.f('ix_file_workflow_transitions_from_state_id'), 'file_workflow_transitions', ['from_state_id'], unique=False)
    op.create_index(op.f('ix_file_workflow_transitions_to_state_id'), 'file_workflow_transitions', ['to_state_id'], unique=False)
    op.create_index(op.f('ix_file_workflow_transitions_triggered_by_user_id'), 'file_workflow_transitions', ['triggered_by_user_id'], unique=False)

    # Create file_assignments table
    op.create_table('file_assignments',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('file_id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('team_id', sa.Integer(), nullable=True),
        sa.Column('role', sa.String(length=50), nullable=False),
        sa.Column('assigned_by_user_id', sa.Integer(), nullable=False),
        sa.Column('assignment_notes', sa.Text(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('is_primary', sa.Boolean(), nullable=False),
        sa.Column('assigned_at', sa.DateTime(), nullable=False),
        sa.Column('unassigned_at', sa.DateTime(), nullable=True),
        sa.Column('unassigned_by_user_id', sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(['assigned_by_user_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['file_id'], ['engagement_files.id'], ),
        sa.ForeignKeyConstraint(['team_id'], ['audit_teams.id'], ),
        sa.ForeignKeyConstraint(['unassigned_by_user_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('file_id', 'user_id', 'role', name='uq_file_assignments_file_user_role')
    )
    op.create_index(op.f('ix_file_assignments_file_id'), 'file_assignments', ['file_id'], unique=False)
    op.create_index(op.f('ix_file_assignments_user_id'), 'file_assignments', ['user_id'], unique=False)
    op.create_index(op.f('ix_file_assignments_assigned_by_user_id'), 'file_assignments', ['assigned_by_user_id'], unique=False)

    # Create file_contexts table
    op.create_table('file_contexts',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('file_id', sa.Integer(), nullable=False),
        sa.Column('engagement_type', sa.String(length=50), nullable=False),
        sa.Column('service_level', sa.String(length=50), nullable=False),
        sa.Column('client_industry', sa.String(length=100), nullable=True),
        sa.Column('client_size', sa.String(length=50), nullable=True),
        sa.Column('regulatory_framework', sa.String(length=50), nullable=False),
        sa.Column('compliance_requirements', sa.Text(), nullable=True),
        sa.Column('risk_level', sa.String(length=20), nullable=False),
        sa.Column('materiality_threshold', sa.Integer(), nullable=True),
        sa.Column('context_notes', sa.Text(), nullable=True),
        sa.Column('is_locked', sa.Boolean(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.Column('locked_at', sa.DateTime(), nullable=True),
        sa.Column('locked_by_user_id', sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(['file_id'], ['engagement_files.id'], ),
        sa.ForeignKeyConstraint(['locked_by_user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('file_id', name='uq_file_contexts_file_id')
    )
    op.create_index(op.f('ix_file_contexts_file_id'), 'file_contexts', ['file_id'], unique=True)


def downgrade() -> None:
    # Drop file_contexts table
    op.drop_table('file_contexts')
    
    # Drop file_assignments table
    op.drop_table('file_assignments')
    
    # Drop file_workflow_transitions table
    op.drop_table('file_workflow_transitions')
    
    # Drop file_workflow_states table
    op.drop_table('file_workflow_states')
