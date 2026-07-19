"""Reporting System and Additional Tables - Complete Schema

This migration creates reporting system tables and other missing tables
to complete the schema alignment with current models.

Revision ID: 005_reporting_system
Revises: 004_processing_quality
Create Date: 2026-04-16 12:10:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '005_reporting_system'
down_revision: Union[str, None] = '004_processing_quality'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Create reporting system tables
    op.create_table('report_assemblies',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('file_id', sa.Integer(), nullable=False),
        sa.Column('report_type', sa.String(length=50), nullable=False),
        sa.Column('report_format', sa.String(length=20), nullable=False),
        sa.Column('report_language', sa.String(length=10), nullable=False),
        sa.Column('report_title', sa.String(length=255), nullable=False),
        sa.Column('report_subtitle', sa.String(length=255), nullable=True),
        sa.Column('report_status', sa.String(length=50), nullable=False),
        sa.Column('generation_method', sa.String(length=50), nullable=False),
        sa.Column('template_used', sa.String(length=100), nullable=True),
        sa.Column('report_metadata', sa.Text(), nullable=True),
        sa.Column('generation_started_at', sa.DateTime(), nullable=True),
        sa.Column('generation_completed_at', sa.DateTime(), nullable=True),
        sa.Column('output_file_path', sa.String(length=500), nullable=True),
        sa.Column('output_file_size', sa.Integer(), nullable=True),
        sa.Column('generated_by_user_id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['file_id'], ['engagement_files.id'], ),
        sa.ForeignKeyConstraint(['generated_by_user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_report_assemblies_file_id'), 'report_assemblies', ['file_id'], unique=False)
    op.create_index(op.f('ix_report_assemblies_generated_by_user_id'), 'report_assemblies', ['generated_by_user_id'], unique=False)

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
        sa.ForeignKeyConstraint(['report_id'], ['report_assemblies.id'], ),
        sa.ForeignKeyConstraint(['verified_by_user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('report_id', 'component_type', 'component_id', name='uq_report_traceability_report_component')
    )
    op.create_index(op.f('ix_report_traceability_report_id'), 'report_traceability', ['report_id'], unique=False)
    op.create_index(op.f('ix_report_traceability_created_by_user_id'), 'report_traceability', ['created_by_user_id'], unique=False)
    op.create_index(op.f('ix_report_traceability_verified_by_user_id'), 'report_traceability', ['verified_by_user_id'], unique=False)

    op.create_table('composite_packages',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('file_id', sa.Integer(), nullable=False),
        sa.Column('package_type', sa.String(length=50), nullable=False),
        sa.Column('package_name', sa.String(length=255), nullable=False),
        sa.Column('package_description', sa.Text(), nullable=True),
        sa.Column('package_format', sa.String(length=20), nullable=False),
        sa.Column('package_status', sa.String(length=50), nullable=False),
        sa.Column('included_reports', sa.Text(), nullable=True),
        sa.Column('included_attachments', sa.Text(), nullable=True),
        sa.Column('package_metadata', sa.Text(), nullable=True),
        sa.Column('assembly_started_at', sa.DateTime(), nullable=True),
        sa.Column('assembly_completed_at', sa.DateTime(), nullable=True),
        sa.Column('output_file_path', sa.String(length=500), nullable=True),
        sa.Column('output_file_size', sa.Integer(), nullable=True),
        sa.Column('assembled_by_user_id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['assembled_by_user_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['file_id'], ['engagement_files.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_composite_packages_file_id'), 'composite_packages', ['file_id'], unique=False)
    op.create_index(op.f('ix_composite_packages_assembled_by_user_id'), 'composite_packages', ['assembled_by_user_id'], unique=False)

    # 2. Create trial balance version table
    op.create_table('trial_balance_versions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('engagement_file_id', sa.Integer(), nullable=False),
        sa.Column('version_number', sa.Integer(), nullable=False),
        sa.Column('version_label', sa.String(length=100), nullable=True),
        sa.Column('version_type', sa.String(length=50), nullable=False),
        sa.Column('source_filename', sa.String(length=255), nullable=True),
        sa.Column('stored_filename', sa.String(length=255), nullable=True),
        sa.Column('file_size', sa.Integer(), nullable=True),
        sa.Column('row_count', sa.Integer(), nullable=True),
        sa.Column('account_count', sa.Integer(), nullable=True),
        sa.Column('total_debit', sa.Numeric(precision=20, scale=2), nullable=True),
        sa.Column('total_credit', sa.Numeric(precision=20, scale=2), nullable=True),
        sa.Column('is_balanced', sa.Boolean(), nullable=True),
        sa.Column('validation_status', sa.String(length=50), nullable=True),
        sa.Column('validation_errors', sa.Text(), nullable=True),
        sa.Column('processing_status', sa.String(length=50), nullable=True),
        sa.Column('processing_metadata', sa.Text(), nullable=True),
        sa.Column('created_by_user_id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['created_by_user_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['engagement_file_id'], ['engagement_files.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('engagement_file_id', 'version_number', name='uq_trial_balance_versions_file_version')
    )
    op.create_index(op.f('ix_trial_balance_versions_engagement_file_id'), 'trial_balance_versions', ['engagement_file_id'], unique=False)
    op.create_index(op.f('ix_trial_balance_versions_created_by_user_id'), 'trial_balance_versions', ['created_by_user_id'], unique=False)

    # 3. Create classification memory and schema tables
    op.create_table('classification_schemas',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('code', sa.String(length=100), nullable=False),
        sa.Column('name_ar', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('schema_version', sa.String(length=20), nullable=False),
        sa.Column('framework_type', sa.String(length=50), nullable=False),
        sa.Column('country_code', sa.String(length=10), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('is_default', sa.Boolean(), nullable=False),
        sa.Column('schema_structure', sa.Text(), nullable=True),
        sa.Column('created_by_user_id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['created_by_user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('code', name='uq_classification_schemas_code')
    )
    op.create_index(op.f('ix_classification_schemas_code'), 'classification_schemas', ['code'], unique=False)
    op.create_index(op.f('ix_classification_schemas_created_by_user_id'), 'classification_schemas', ['created_by_user_id'], unique=False)

    op.create_table('classification_memories',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('schema_id', sa.Integer(), nullable=False),
        sa.Column('account_code_pattern', sa.String(length=100), nullable=False),
        sa.Column('account_name_pattern', sa.String(length=255), nullable=True),
        sa.Column('classification_path', sa.String(length=500), nullable=False),
        sa.Column('classification_level', sa.String(length=50), nullable=False),
        sa.Column('confidence_score', sa.Integer(), nullable=True),
        sa.Column('match_method', sa.String(length=50), nullable=False),
        sa.Column('usage_count', sa.Integer(), nullable=False),
        sa.Column('success_count', sa.Integer(), nullable=False),
        sa.Column('last_used_at', sa.DateTime(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('created_by_user_id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['created_by_user_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['schema_id'], ['classification_schemas.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('schema_id', 'account_code_pattern', name='uq_classification_memories_schema_pattern')
    )
    op.create_index(op.f('ix_classification_memories_schema_id'), 'classification_memories', ['schema_id'], unique=False)
    op.create_index(op.f('ix_classification_memories_created_by_user_id'), 'classification_memories', ['created_by_user_id'], unique=False)

    # 4. Create standardized account memory table
    op.create_table('standardized_account_memories',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('account_code', sa.String(length=50), nullable=False),
        sa.Column('account_name_ar', sa.String(length=255), nullable=False),
        sa.Column('account_name_en', sa.String(length=255), nullable=True),
        sa.Column('account_type', sa.String(length=50), nullable=False),
        sa.Column('account_category', sa.String(length=100), nullable=False),
        sa.Column('financial_statement', sa.String(length=50), nullable=False),
        sa.Column('is_balance_sheet', sa.Boolean(), nullable=False),
        sa.Column('is_income_statement', sa.Boolean(), nullable=False),
        sa.Column('is_cash_flow', sa.Boolean(), nullable=False),
        sa.Column('normal_balance', sa.String(length=10), nullable=False),
        sa.Column('parent_account_code', sa.String(length=50), nullable=True),
        sa.Column('account_level', sa.Integer(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('standardization_source', sa.String(length=100), nullable=True),
        sa.Column('created_by_user_id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['created_by_user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('account_code', name='uq_standardized_account_memories_account_code')
    )
    op.create_index(op.f('ix_standardized_account_memories_account_code'), 'standardized_account_memories', ['account_code'], unique=False)
    op.create_index(op.f('ix_standardized_account_memories_created_by_user_id'), 'standardized_account_memories', ['created_by_user_id'], unique=False)

    # 5. Create system registry table
    op.create_table('system_registries',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('registry_key', sa.String(length=255), nullable=False),
        sa.Column('registry_value', sa.Text(), nullable=True),
        sa.Column('value_type', sa.String(length=50), nullable=False),
        sa.Column('category', sa.String(length=100), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('is_encrypted', sa.Boolean(), nullable=False),
        sa.Column('is_system', sa.Boolean(), nullable=False),
        sa.Column('access_level', sa.String(length=50), nullable=False),
        sa.Column('valid_from', sa.DateTime(), nullable=True),
        sa.Column('valid_until', sa.DateTime(), nullable=True),
        sa.Column('created_by_user_id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['created_by_user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('registry_key', name='uq_system_registries_registry_key')
    )
    op.create_index(op.f('ix_system_registries_registry_key'), 'system_registries', ['registry_key'], unique=False)
    op.create_index(op.f('ix_system_registries_category'), 'system_registries', ['category'], unique=False)
    op.create_index(op.f('ix_system_registries_created_by_user_id'), 'system_registries', ['created_by_user_id'], unique=False)

    # 6. Create audit log table
    op.create_table('audit_events',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('entity_type', sa.String(length=100), nullable=False),
        sa.Column('entity_id', sa.Integer(), nullable=False),
        sa.Column('action', sa.String(length=100), nullable=False),
        sa.Column('action_description', sa.String(length=500), nullable=False),
        sa.Column('old_values', sa.Text(), nullable=True),
        sa.Column('new_values', sa.Text(), nullable=True),
        sa.Column('changed_fields', sa.Text(), nullable=True),
        sa.Column('user_id', sa.Integer(), nullable=True),
        sa.Column('organization_id', sa.Integer(), nullable=True),
        sa.Column('ip_address', sa.String(length=45), nullable=True),
        sa.Column('user_agent', sa.String(length=500), nullable=True),
        sa.Column('session_id', sa.String(length=255), nullable=True),
        sa.Column('request_id', sa.String(length=100), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['organization_id'], ['organizations.id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_audit_events_entity_type'), 'audit_events', ['entity_type'], unique=False)
    op.create_index(op.f('ix_audit_events_entity_id'), 'audit_events', ['entity_id'], unique=False)
    op.create_index(op.f('ix_audit_events_action'), 'audit_events', ['action'], unique=False)
    op.create_index(op.f('ix_audit_events_user_id'), 'audit_events', ['user_id'], unique=False)
    op.create_index(op.f('ix_audit_events_organization_id'), 'audit_events', ['organization_id'], unique=False)
    op.create_index(op.f('ix_audit_events_created_at'), 'audit_events', ['created_at'], unique=False)

    # 7. Create company role extensions table
    op.create_table('company_role_extensions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('organization_id', sa.Integer(), nullable=False),
        sa.Column('base_role_id', sa.Integer(), nullable=False),
        sa.Column('extension_code', sa.String(length=100), nullable=False),
        sa.Column('extension_name_ar', sa.String(length=255), nullable=False),
        sa.Column('extension_description', sa.Text(), nullable=True),
        sa.Column('extension_level', sa.String(length=50), nullable=False),
        sa.Column('custom_permissions', sa.Text(), nullable=True),
        sa.Column('access_scope', sa.String(length=100), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('is_default_extension', sa.Boolean(), nullable=False),
        sa.Column('created_by_user_id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['base_role_id'], ['roles.id'], ),
        sa.ForeignKeyConstraint(['created_by_user_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['organization_id'], ['organizations.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('organization_id', 'base_role_id', 'extension_code', name='uq_company_role_extensions_org_role_code')
    )
    op.create_index(op.f('ix_company_role_extensions_organization_id'), 'company_role_extensions', ['organization_id'], unique=False)
    op.create_index(op.f('ix_company_role_extensions_base_role_id'), 'company_role_extensions', ['base_role_id'], unique=False)
    op.create_index(op.f('ix_company_role_extensions_created_by_user_id'), 'company_role_extensions', ['created_by_user_id'], unique=False)


def downgrade() -> None:
    # Drop tables in reverse order
    op.drop_table('company_role_extensions')
    op.drop_table('audit_events')
    op.drop_table('system_registries')
    op.drop_table('standardized_account_memories')
    op.drop_table('classification_memories')
    op.drop_table('classification_schemas')
    op.drop_table('trial_balance_versions')
    op.drop_table('composite_packages')
    op.drop_table('report_traceability')
    op.drop_table('report_assemblies')
