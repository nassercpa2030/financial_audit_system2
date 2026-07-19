"""Platform Foundation - Layer 1

Revision ID: 001
Revises: 
Create Date: 2026-04-09 09:30:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create company_identities table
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

    # Modify subscription_plans table
    op.add_column('subscription_plans', sa.Column('max_storage_gb', sa.Integer(), nullable=True))
    op.add_column('subscription_plans', sa.Column('annual_price', sa.Integer(), nullable=True))
    op.add_column('subscription_plans', sa.Column('monthly_price', sa.Integer(), nullable=True))
    op.add_column('subscription_plans', sa.Column('billing_cycle', sa.String(length=20), nullable=False, server_default='annual'))
    op.add_column('subscription_plans', sa.Column('features', sa.Text(), nullable=True))
    op.add_column('subscription_plans', sa.Column('is_public', sa.Boolean(), nullable=False, server_default='true'))

    # Modify organization_subscriptions table
    op.add_column('organization_subscriptions', sa.Column('billing_cycle', sa.String(length=20), nullable=False, server_default='annual'))
    op.add_column('organization_subscriptions', sa.Column('price', sa.Integer(), nullable=True))
    op.add_column('organization_subscriptions', sa.Column('payment_status', sa.String(length=50), nullable=False, server_default='pending'))
    op.add_column('organization_subscriptions', sa.Column('last_payment_date', sa.Date(), nullable=True))
    op.add_column('organization_subscriptions', sa.Column('next_payment_date', sa.Date(), nullable=True))
    op.add_column('organization_subscriptions', sa.Column('payment_method', sa.String(length=50), nullable=True))
    op.add_column('organization_subscriptions', sa.Column('current_users', sa.Integer(), nullable=False, server_default='0'))
    op.add_column('organization_subscriptions', sa.Column('current_active_files', sa.Integer(), nullable=False, server_default='0'))
    op.add_column('organization_subscriptions', sa.Column('current_storage_gb', sa.Integer(), nullable=False, server_default='0'))
    op.add_column('organization_subscriptions', sa.Column('is_entitled_to_service', sa.Boolean(), nullable=False, server_default='true'))


def downgrade() -> None:
    # Drop company_identities table
    op.drop_table('company_identities')
    
    # Remove columns from subscription_plans
    op.drop_column('subscription_plans', 'is_public')
    op.drop_column('subscription_plans', 'features')
    op.drop_column('subscription_plans', 'billing_cycle')
    op.drop_column('subscription_plans', 'monthly_price')
    op.drop_column('subscription_plans', 'annual_price')
    op.drop_column('subscription_plans', 'max_storage_gb')
    
    # Remove columns from organization_subscriptions
    op.drop_column('organization_subscriptions', 'is_entitled_to_service')
    op.drop_column('organization_subscriptions', 'current_storage_gb')
    op.drop_column('organization_subscriptions', 'current_active_files')
    op.drop_column('organization_subscriptions', 'current_users')
    op.drop_column('organization_subscriptions', 'payment_method')
    op.drop_column('organization_subscriptions', 'next_payment_date')
    op.drop_column('organization_subscriptions', 'last_payment_date')
    op.drop_column('organization_subscriptions', 'payment_status')
    op.drop_column('organization_subscriptions', 'price')
    op.drop_column('organization_subscriptions', 'billing_cycle')
