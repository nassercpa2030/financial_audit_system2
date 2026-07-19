"""Organization & Access Foundation - Layer 2

Revision ID: 002
Revises: 001
Create Date: 2026-04-09 09:45:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '002'
down_revision: Union[str, None] = '001'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create company_role_extensions table
    op.create_table('company_role_extensions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('organization_id', sa.Integer(), nullable=False),
        sa.Column('base_role_id', sa.Integer(), nullable=False),
        sa.Column('extension_name', sa.String(length=100), nullable=False),
        sa.Column('extension_description', sa.Text(), nullable=True),
        sa.Column('extension_type', sa.String(length=50), nullable=False),
        sa.Column('extension_config', sa.Text(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('requires_approval', sa.Boolean(), nullable=False),
        sa.Column('approved_by_user_id', sa.Integer(), nullable=True),
        sa.Column('approved_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['approved_by_user_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['base_role_id'], ['roles.id'], ),
        sa.ForeignKeyConstraint(['organization_id'], ['organizations.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('organization_id', 'base_role_id', name='uq_company_role_extensions_org_role')
    )
    op.create_index(op.f('ix_company_role_extensions_base_role_id'), 'company_role_extensions', ['base_role_id'], unique=False)
    op.create_index(op.f('ix_company_role_extensions_organization_id'), 'company_role_extensions', ['organization_id'], unique=False)

    # Create user_company_role_extensions table
    op.create_table('user_company_role_extensions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('company_role_extension_id', sa.Integer(), nullable=False),
        sa.Column('assigned_by_user_id', sa.Integer(), nullable=False),
        sa.Column('assigned_at', sa.DateTime(), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['assigned_by_user_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['company_role_extension_id'], ['company_role_extensions.id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id', 'company_role_extension_id', name='uq_user_company_role_extensions_user_ext')
    )
    op.create_index(op.f('ix_user_company_role_extensions_company_role_extension_id'), 'user_company_role_extensions', ['company_role_extension_id'], unique=False)
    op.create_index(op.f('ix_user_company_role_extensions_user_id'), 'user_company_role_extensions', ['user_id'], unique=False)

    # Modify audit_teams table for Flat Teams
    op.add_column('audit_teams', sa.Column('team_type', sa.String(length=50), nullable=False, server_default='audit'))
    op.add_column('audit_teams', sa.Column('max_members', sa.Integer(), nullable=True))
    op.add_column('audit_teams', sa.Column('current_member_count', sa.Integer(), nullable=False, server_default='0'))

    # Modify roles table for Static Core with Extensions
    op.add_column('roles', sa.Column('role_category', sa.String(length=50), nullable=False, server_default='audit'))
    op.add_column('roles', sa.Column('role_level', sa.String(length=20), nullable=False, server_default='user'))
    op.add_column('roles', sa.Column('is_core', sa.Boolean(), nullable=False, server_default='true'))
    op.add_column('roles', sa.Column('allows_extensions', sa.Boolean(), nullable=False, server_default='false'))
    op.add_column('roles', sa.Column('scope_limitation', sa.String(length=100), nullable=True))

    # Modify permissions table for Visibility Rules
    op.add_column('permissions', sa.Column('visibility_scope', sa.String(length=50), nullable=False, server_default='organization'))
    op.add_column('permissions', sa.Column('requires_organization_context', sa.Boolean(), nullable=False, server_default='true'))
    op.add_column('permissions', sa.Column('resource_type', sa.String(length=50), nullable=False))
    op.add_column('permissions', sa.Column('action_type', sa.String(length=50), nullable=False))
    op.add_column('permissions', sa.Column('is_system', sa.Boolean(), nullable=False, server_default='false'))
    op.add_column('permissions', sa.Column('is_sensitive', sa.Boolean(), nullable=False, server_default='false'))


def downgrade() -> None:
    # Drop user_company_role_extensions table first (depends on company_role_extensions)
    op.drop_table('user_company_role_extensions')
    
    # Drop company_role_extensions table
    op.drop_table('company_role_extensions')
    
    # Remove columns from audit_teams
    op.drop_column('audit_teams', 'current_member_count')
    op.drop_column('audit_teams', 'max_members')
    op.drop_column('audit_teams', 'team_type')
    
    # Remove columns from roles
    op.drop_column('roles', 'scope_limitation')
    op.drop_column('roles', 'allows_extensions')
    op.drop_column('roles', 'is_core')
    op.drop_column('roles', 'role_level')
    op.drop_column('roles', 'role_category')
    
    # Remove columns from permissions
    op.drop_column('permissions', 'is_sensitive')
    op.drop_column('permissions', 'is_system')
    op.drop_column('permissions', 'action_type')
    op.drop_column('permissions', 'resource_type')
    op.drop_column('permissions', 'requires_organization_context')
    op.drop_column('permissions', 'visibility_scope')
