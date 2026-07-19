"""Initial Schema - Core Database Foundation

This migration creates the fundamental database schema from scratch.
It establishes all core tables needed for the financial draft system.

Revision ID: 001_initial
Revises: 
Create Date: 2026-04-16 11:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '001_initial'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Create organizations table (basic - no dependencies)
    op.create_table('organizations',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('commercial_register_no', sa.String(length=100), nullable=True),
        sa.Column('tax_id', sa.String(length=100), nullable=True),
        sa.Column('address_line1', sa.String(length=255), nullable=True),
        sa.Column('address_line2', sa.String(length=255), nullable=True),
        sa.Column('city', sa.String(length=100), nullable=True),
        sa.Column('postal_code', sa.String(length=20), nullable=True),
        sa.Column('country', sa.String(length=100), nullable=True),
        sa.Column('phone', sa.String(length=50), nullable=True),
        sa.Column('fax', sa.String(length=50), nullable=True),
        sa.Column('email', sa.String(length=255), nullable=True),
        sa.Column('website', sa.String(length=255), nullable=True),
        sa.Column('logo_url', sa.String(length=500), nullable=True),
        sa.Column('primary_color', sa.String(length=7), nullable=True),
        sa.Column('secondary_color', sa.String(length=7), nullable=True),
        sa.Column('authorized_signatory_name', sa.String(length=255), nullable=True),
        sa.Column('authorized_signatory_title', sa.String(length=255), nullable=True),
        sa.Column('authorized_signatory_signature_url', sa.String(length=500), nullable=True),
        sa.Column('official_seal_url', sa.String(length=500), nullable=True),
        sa.Column('legal_form', sa.String(length=100), nullable=True),
        sa.Column('industry_sector', sa.String(length=100), nullable=True),
        sa.Column('establishment_date', sa.DateTime(), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('is_verified', sa.Boolean(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_organizations_commercial_register_no'), 'organizations', ['commercial_register_no'], unique=False)
    op.create_index(op.f('ix_organizations_tax_id'), 'organizations', ['tax_id'], unique=False)

    # 2. Create roles table (reference - depends only on organizations)
    op.create_table('roles',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('code', sa.String(length=50), nullable=False),
        sa.Column('public_code', sa.String(length=50), nullable=True),
        sa.Column('name_ar', sa.String(length=100), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('role_category', sa.String(length=50), nullable=False, server_default='audit'),
        sa.Column('role_level', sa.String(length=20), nullable=False, server_default='user'),
        sa.Column('is_system', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('is_core', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('allows_extensions', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('scope_limitation', sa.String(length=100), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('public_code', name='uq_roles_public_code')
    )
    op.create_index(op.f('ix_roles_code'), 'roles', ['code'], unique=True)

    # 3. Create permissions table (reference - no dependencies)
    op.create_table('permissions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('code', sa.String(length=100), nullable=False),
        sa.Column('name_ar', sa.String(length=150), nullable=False),
        sa.Column('group_key', sa.String(length=50), nullable=False),
        sa.Column('group_label', sa.String(length=100), nullable=False),
        sa.Column('visibility_scope', sa.String(length=50), nullable=False, server_default='organization'),
        sa.Column('requires_organization_context', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('resource_type', sa.String(length=50), nullable=False),
        sa.Column('action_type', sa.String(length=50), nullable=False),
        sa.Column('is_system', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('is_sensitive', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('code', name='uq_permissions_code')
    )
    op.create_index(op.f('ix_permissions_code'), 'permissions', ['code'], unique=True)

    # 4. Create users table (dependent - depends on organizations, roles)
    op.create_table('users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('public_code', sa.String(length=50), nullable=True),
        sa.Column('username', sa.String(length=100), nullable=False),
        sa.Column('full_name', sa.String(length=150), nullable=False),
        sa.Column('password_hash', sa.String(length=255), nullable=False),
        sa.Column('organization_id', sa.Integer(), nullable=True),
        sa.Column('role_id', sa.Integer(), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['organization_id'], ['organizations.id'], ),
        sa.ForeignKeyConstraint(['role_id'], ['roles.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('username', name='uq_users_username')
    )
    op.create_index(op.f('ix_users_username'), 'users', ['username'], unique=False)
    op.create_index(op.f('ix_users_public_code'), 'users', ['public_code'], unique=False)
    op.create_index(op.f('ix_users_organization_id'), 'users', ['organization_id'], unique=False)
    op.create_index(op.f('ix_users_role_id'), 'users', ['role_id'], unique=False)

    # 5. Create audit_teams table (dependent - depends on organizations, users)
    op.create_table('audit_teams',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('code', sa.String(length=50), nullable=False),
        sa.Column('public_code', sa.String(length=50), nullable=True),
        sa.Column('name_ar', sa.String(length=150), nullable=False),
        sa.Column('organization_id', sa.Integer(), nullable=True),
        sa.Column('manager_user_id', sa.Integer(), nullable=True),
        sa.Column('team_type', sa.String(length=50), nullable=False, server_default='audit'),
        sa.Column('max_members', sa.Integer(), nullable=True),
        sa.Column('current_member_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['organization_id'], ['organizations.id'], ),
        sa.ForeignKeyConstraint(['manager_user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('code', name='uq_audit_teams_code'),
        sa.UniqueConstraint('public_code', name='uq_audit_teams_public_code')
    )
    op.create_index(op.f('ix_audit_teams_code'), 'audit_teams', ['code'], unique=False)

    # 6. Add team_id foreign key to users table now that audit_teams exists
    op.add_column('users', sa.Column('team_id', sa.Integer(), nullable=True))
    # Skip foreign key creation in SQLite environment
    # op.create_foreign_key('fk_users_team_id', 'users', 'audit_teams', ['team_id'], ['id'])
    op.create_index(op.f('ix_users_team_id'), 'users', ['team_id'], unique=False)

    # 7. Create role_permissions junction table (junction - depends on roles, permissions)
    op.create_table('role_permissions',
        sa.Column('role_id', sa.Integer(), nullable=False),
        sa.Column('permission_id', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(['permission_id'], ['permissions.id'], ),
        sa.ForeignKeyConstraint(['role_id'], ['roles.id'], ),
        sa.PrimaryKeyConstraint('role_id', 'permission_id')
    )

    # 8. Create engagement_files table (dependent - depends on organizations, users)
    op.create_table('engagement_files',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('client_name', sa.String(length=255), nullable=False),
        sa.Column('period_end', sa.Date(), nullable=False),
        sa.Column('fiscal_year_label', sa.String(length=50), nullable=False),
        sa.Column('organization_id', sa.Integer(), nullable=False),
        sa.Column('created_by_user_id', sa.Integer(), nullable=False),
        sa.Column('updated_by_user_id', sa.Integer(), nullable=True),
        sa.Column('workflow_state', sa.String(length=50), nullable=False, server_default='draft'),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['created_by_user_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['updated_by_user_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['organization_id'], ['organizations.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_engagement_files_organization_id'), 'engagement_files', ['organization_id'], unique=False)
    op.create_index(op.f('ix_engagement_files_client_name'), 'engagement_files', ['client_name'], unique=False)


def downgrade() -> None:
    # Drop tables in reverse order of creation (respecting foreign keys)
    op.drop_table('engagement_files')
    op.drop_table('role_permissions')
    op.drop_index(op.f('ix_users_team_id'), table_name='users')
    # Skip constraint drop in SQLite environment
    # op.drop_constraint('fk_users_team_id', table_name='users', type_='foreignkey')
    op.drop_column('users', 'team_id')
    op.drop_table('audit_teams')
    op.drop_table('users')
    op.drop_table('permissions')
    op.drop_table('roles')
    op.drop_table('organizations')
