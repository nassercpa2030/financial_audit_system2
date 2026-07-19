"""Platform Extensions - Add Extended Tables

This migration adds platform-specific tables that depend on baseline tables.
Replaces problematic parts of 001_platform_foundation.py.

Revision ID: 002_platform
Revises: 001_baseline
Create Date: 2026-04-16 10:50:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '002_platform'
down_revision: Union[str, None] = '001_baseline'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create company_identities table (now safe with organizations existing)
    op.create_table('company_identities',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('organization_id', sa.Integer(), nullable=False),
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
        sa.ForeignKeyConstraint(['organization_id'], ['organizations.id'], ),
        sa.UniqueConstraint('organization_id', name='uq_company_identities_organization_id'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_company_identities_commercial_register_no'), 'company_identities', ['commercial_register_no'], unique=False)
    op.create_index(op.f('ix_company_identities_organization_id'), 'company_identities', ['organization_id'], unique=True)
    op.create_index(op.f('ix_company_identities_tax_id'), 'company_identities', ['tax_id'], unique=False)

    # Create subscription_plans table
    op.create_table('subscription_plans',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('max_storage_gb', sa.Integer(), nullable=True),
        sa.Column('annual_price', sa.Integer(), nullable=True),
        sa.Column('monthly_price', sa.Integer(), nullable=True),
        sa.Column('billing_cycle', sa.String(length=20), nullable=False, server_default='annual'),
        sa.Column('features', sa.Text(), nullable=True),
        sa.Column('is_public', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_subscription_plans_name'), 'subscription_plans', ['name'], unique=True)

    # Create organization_subscriptions table
    op.create_table('organization_subscriptions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('organization_id', sa.Integer(), nullable=False),
        sa.Column('subscription_plan_id', sa.Integer(), nullable=False),
        sa.Column('billing_cycle', sa.String(length=20), nullable=False, server_default='annual'),
        sa.Column('price', sa.Integer(), nullable=True),
        sa.Column('payment_status', sa.String(length=50), nullable=False, server_default='pending'),
        sa.Column('last_payment_date', sa.Date(), nullable=True),
        sa.Column('next_payment_date', sa.Date(), nullable=True),
        sa.Column('payment_method', sa.String(length=50), nullable=True),
        sa.Column('current_users', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('current_active_files', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('current_storage_gb', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('is_entitled_to_service', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('started_at', sa.Date(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['organization_id'], ['organizations.id'], ),
        sa.ForeignKeyConstraint(['subscription_plan_id'], ['subscription_plans.id'], ),
        sa.UniqueConstraint('organization_id', name='uq_organization_subscriptions_organization_id'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_organization_subscriptions_organization_id'), 'organization_subscriptions', ['organization_id'], unique=True)

    # Update alembic version
    op.bulk_insert(op.bulk_insert_mappings('alembic_version', [{'version_num': '002_platform'}]))


def downgrade() -> None:
    # Drop tables in reverse order
    op.drop_table('organization_subscriptions')
    op.drop_table('subscription_plans')
    op.drop_table('company_identities')
    
    # Revert alembic version
    op.execute("DELETE FROM alembic_version WHERE version_num = '002_platform'")
