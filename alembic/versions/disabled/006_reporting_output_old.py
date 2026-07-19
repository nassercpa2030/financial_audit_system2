"""Reporting & Output - Layer 6

Revision ID: 006
Revises: 005
Create Date: 2026-04-09 10:45:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '006'
down_revision: Union[str, None] = '005'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create report_assemblies table
    op.create_table('report_assemblies',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('file_id', sa.Integer(), nullable=False),
        sa.Column('report_type', sa.String(length=50), nullable=False),
        sa.Column('report_title', sa.String(length=255), nullable=False),
        sa.Column('report_status', sa.String(length=50), nullable=False),
        sa.Column('include_financial_statements', sa.Boolean(), nullable=False),
        sa.Column('include_notes', sa.Boolean(), nullable=False),
        sa.Column('include_quality_summary', sa.Boolean(), nullable=False),
        sa.Column('components_json', sa.Text(), nullable=True),
        sa.Column('assembly_order', sa.Text(), nullable=True),
        sa.Column('use_company_branding', sa.Boolean(), nullable=False),
        sa.Column('custom_header', sa.Text(), nullable=True),
        sa.Column('custom_footer', sa.Text(), nullable=True),
        sa.Column('assembled_by_user_id', sa.Integer(), nullable=False),
        sa.Column('approved_by_user_id', sa.Integer(), nullable=True),
        sa.Column('assembled_at', sa.DateTime(), nullable=False),
        sa.Column('approved_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['approved_by_user_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['assembled_by_user_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['file_id'], ['engagement_files.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_report_assemblies_assembled_by_user_id'), 'report_assemblies', ['assembled_by_user_id'], unique=False)
    op.create_index(op.f('ix_report_assemblies_file_id'), 'report_assemblies', ['file_id'], unique=False)

    # Create dynamic_notes table
    op.create_table('dynamic_notes',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('report_assembly_id', sa.Integer(), nullable=False),
        sa.Column('note_number', sa.Integer(), nullable=False),
        sa.Column('note_title', sa.String(length=255), nullable=False),
        sa.Column('note_category', sa.String(length=50), nullable=False),
        sa.Column('template_code', sa.String(length=100), nullable=False),
        sa.Column('template_version', sa.String(length=20), nullable=False),
        sa.Column('template_content', sa.Text(), nullable=False),
        sa.Column('bound_content', sa.Text(), nullable=False),
        sa.Column('data_bindings', sa.Text(), nullable=True),
        sa.Column('bound_accounts', sa.Text(), nullable=True),
        sa.Column('note_status', sa.String(length=50), nullable=False),
        sa.Column('created_by_user_id', sa.Integer(), nullable=False),
        sa.Column('reviewed_by_user_id', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('bound_at', sa.DateTime(), nullable=False),
        sa.Column('reviewed_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['created_by_user_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['report_assembly_id'], ['report_assemblies.id'], ),
        sa.ForeignKeyConstraint(['reviewed_by_user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('report_assembly_id', 'note_number', name='uq_dynamic_notes_assembly_number')
    )
    op.create_index(op.f('ix_dynamic_notes_created_by_user_id'), 'dynamic_notes', ['created_by_user_id'], unique=False)
    op.create_index(op.f('ix_dynamic_notes_report_assembly_id'), 'dynamic_notes', ['report_assembly_id'], unique=False)

    # Create export_jobs table
    op.create_table('export_jobs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('report_assembly_id', sa.Integer(), nullable=False),
        sa.Column('export_type', sa.String(length=50), nullable=False),
        sa.Column('export_format', sa.String(length=50), nullable=False),
        sa.Column('export_options', sa.Text(), nullable=True),
        sa.Column('template_used', sa.String(length=100), nullable=True),
        sa.Column('export_status', sa.String(length=50), nullable=False),
        sa.Column('output_filename', sa.String(length=255), nullable=False),
        sa.Column('output_path', sa.String(length=500), nullable=False),
        sa.Column('output_size', sa.Integer(), nullable=True),
        sa.Column('processing_started_at', sa.DateTime(), nullable=True),
        sa.Column('processing_completed_at', sa.DateTime(), nullable=True),
        sa.Column('processing_duration', sa.Integer(), nullable=True),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('error_details', sa.Text(), nullable=True),
        sa.Column('requested_by_user_id', sa.Integer(), nullable=False),
        sa.Column('requested_at', sa.DateTime(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['report_assembly_id'], ['report_assemblies.id'], ),
        sa.ForeignKeyConstraint(['requested_by_user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_export_jobs_report_assembly_id'), 'export_jobs', ['report_assembly_id'], unique=False)
    op.create_index(op.f('ix_export_jobs_requested_by_user_id'), 'export_jobs', ['requested_by_user_id'], unique=False)

    # Create composite_packages table
    op.create_table('composite_packages',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('file_id', sa.Integer(), nullable=False),
        sa.Column('package_code', sa.String(length=50), nullable=False),
        sa.Column('package_name', sa.String(length=255), nullable=False),
        sa.Column('package_type', sa.String(length=50), nullable=False),
        sa.Column('package_status', sa.String(length=50), nullable=False),
        sa.Column('version', sa.String(length=20), nullable=False),
        sa.Column('component_list', sa.Text(), nullable=False),
        sa.Column('package_structure', sa.Text(), nullable=True),
        sa.Column('issued_at', sa.DateTime(), nullable=True),
        sa.Column('issued_by_user_id', sa.Integer(), nullable=True),
        sa.Column('is_encrypted', sa.Boolean(), nullable=False),
        sa.Column('access_code', sa.String(length=100), nullable=True),
        sa.Column('total_size', sa.Integer(), nullable=True),
        sa.Column('component_count', sa.Integer(), nullable=False),
        sa.Column('created_by_user_id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('assembled_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['created_by_user_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['file_id'], ['engagement_files.id'], ),
        sa.ForeignKeyConstraint(['issued_by_user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('package_code', name='uq_composite_packages_package_code')
    )
    op.create_index(op.f('ix_composite_packages_created_by_user_id'), 'composite_packages', ['created_by_user_id'], unique=False)
    op.create_index(op.f('ix_composite_packages_file_id'), 'composite_packages', ['file_id'], unique=False)

    # Create package_export_jobs table
    op.create_table('package_export_jobs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('composite_package_id', sa.Integer(), nullable=False),
        sa.Column('export_job_id', sa.Integer(), nullable=False),
        sa.Column('component_role', sa.String(length=50), nullable=False),
        sa.Column('display_order', sa.Integer(), nullable=False),
        sa.Column('added_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['composite_package_id'], ['composite_packages.id'], ),
        sa.ForeignKeyConstraint(['export_job_id'], ['export_jobs.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('composite_package_id', 'export_job_id', name='uq_package_export_jobs_package_job')
    )
    op.create_index(op.f('ix_package_export_jobs_composite_package_id'), 'package_export_jobs', ['composite_package_id'], unique=False)
    op.create_index(op.f('ix_package_export_jobs_export_job_id'), 'package_export_jobs', ['export_job_id'], unique=False)

    # Add proper foreign key for report_id in report_traceability
    # component_id remains without FK constraint for polymorphic reference
    op.create_foreign_key('fk_report_traceability_report_id', 'report_traceability', 'report_assemblies', ['report_id'], ['id'])


def downgrade() -> None:
    # Drop foreign key for report_traceability
    op.drop_constraint('fk_report_traceability_report_id', 'report_traceability', type_='foreignkey')
    
    # Drop package_export_jobs table
    op.drop_table('package_export_jobs')
    
    # Drop composite_packages table
    op.drop_table('composite_packages')
    
    # Drop export_jobs table
    op.drop_table('export_jobs')
    
    # Drop dynamic_notes table
    op.drop_table('dynamic_notes')
    
    # Drop report_assemblies table
    op.drop_table('report_assemblies')
