"""007_fix_schema_mismatches

Revision ID: e70d0b53dce6
Revises: 006_complete_coverage
Create Date: 2026-04-17 21:07:45.662928

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'e70d0b53dce6'
down_revision = '006_complete_coverage'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 1. Remove extra columns from organizations table that don't exist in the model
    # Keep only: id, code, name_ar, is_active, created_at, updated_at
    extra_columns = [
        'name', 'commercial_register_no', 'tax_id', 'address_line1', 'address_line2',
        'city', 'postal_code', 'country', 'phone', 'fax', 'email', 'website',
        'logo_url', 'primary_color', 'secondary_color', 'authorized_signatory_name',
        'authorized_signatory_title', 'authorized_signatory_signature_url',
        'official_seal_url', 'legal_form', 'industry_sector', 'establishment_date',
        'notes', 'is_verified'
    ]
    
    for column in extra_columns:
        try:
            op.drop_column('organizations', column)
        except:
            pass  # Column might not exist
    
    # 2. Add missing foreign key constraint for users.team_id -> audit_teams.id
    try:
        op.create_foreign_key('fk_users_team_id', 'users', 'audit_teams', ['team_id'], ['id'])
    except:
        pass  # Constraint might already exist


def downgrade() -> None:
    # 1. Add back the extra columns to organizations table
    # Note: We can't restore the data, just the structure
    op.add_column('organizations', sa.Column('name', sa.String(length=255), nullable=True))
    op.add_column('organizations', sa.Column('commercial_register_no', sa.String(length=100), nullable=True))
    op.add_column('organizations', sa.Column('tax_id', sa.String(length=50), nullable=True))
    op.add_column('organizations', sa.Column('address_line1', sa.String(length=255), nullable=True))
    op.add_column('organizations', sa.Column('address_line2', sa.String(length=255), nullable=True))
    op.add_column('organizations', sa.Column('city', sa.String(length=100), nullable=True))
    op.add_column('organizations', sa.Column('postal_code', sa.String(length=20), nullable=True))
    op.add_column('organizations', sa.Column('country', sa.String(length=100), nullable=True))
    op.add_column('organizations', sa.Column('phone', sa.String(length=50), nullable=True))
    op.add_column('organizations', sa.Column('fax', sa.String(length=50), nullable=True))
    op.add_column('organizations', sa.Column('email', sa.String(length=255), nullable=True))
    op.add_column('organizations', sa.Column('website', sa.String(length=500), nullable=True))
    op.add_column('organizations', sa.Column('logo_url', sa.String(length=500), nullable=True))
    op.add_column('organizations', sa.Column('primary_color', sa.String(length=20), nullable=True))
    op.add_column('organizations', sa.Column('secondary_color', sa.String(length=20), nullable=True))
    op.add_column('organizations', sa.Column('authorized_signatory_name', sa.String(length=255), nullable=True))
    op.add_column('organizations', sa.Column('authorized_signatory_title', sa.String(length=255), nullable=True))
    op.add_column('organizations', sa.Column('authorized_signatory_signature_url', sa.String(length=500), nullable=True))
    op.add_column('organizations', sa.Column('official_seal_url', sa.String(length=500), nullable=True))
    op.add_column('organizations', sa.Column('legal_form', sa.String(length=100), nullable=True))
    op.add_column('organizations', sa.Column('industry_sector', sa.String(length=100), nullable=True))
    op.add_column('organizations', sa.Column('establishment_date', sa.DateTime(), nullable=True))
    op.add_column('organizations', sa.Column('notes', sa.Text(), nullable=True))
    op.add_column('organizations', sa.Column('is_verified', sa.Boolean(), nullable=True))
    
    # 2. Drop the foreign key constraint
    try:
        op.drop_constraint('fk_users_team_id', 'users', type_='foreignkey')
    except:
        pass
