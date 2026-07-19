"""Schema Alignment - Models to Database Consistency

This migration aligns the database schema with the current models to close consistency gaps.
It addresses critical mismatches between models and existing migrations.

Revision ID: 003_schema_alignment
Revises: 002_platform
Create Date: 2026-04-16 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '003_schema_alignment'
down_revision: Union[str, None] = '002_platform'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Fix organizations table - align with Organization model
    # Drop old columns that are not in the model
    # Drop indexes that may not exist
    op.drop_index(op.f('ix_organizations_commercial_register_no'), table_name='organizations')
    op.drop_index(op.f('ix_organizations_tax_id'), table_name='organizations')
    # No columns to drop from organizations table - already clean
    
    # Add new columns that are in the model but not in migration
    # Check if columns already exist before adding them
    connection = op.get_bind()
    inspector = sa.inspect(connection)
    existing_columns = [col['name'] for col in inspector.get_columns('organizations')]
    
    if 'code' not in existing_columns:
        op.add_column('organizations', sa.Column('code', sa.String(length=100), nullable=False))
    if 'name_ar' not in existing_columns:
        op.add_column('organizations', sa.Column('name_ar', sa.String(length=255), nullable=False))
    
    # Create correct indexes
    # Check if index already exists before creating it
    existing_indexes = inspector.get_indexes('organizations')
    index_names = [idx['name'] for idx in existing_indexes]
    
    if 'ix_organizations_code' not in index_names:
        op.create_index(op.f('ix_organizations_code'), 'organizations', ['code'], unique=False)
    # Create constraint
    op.create_unique_constraint('uq_organizations_code', 'organizations', ['code'])

    # 2. Fix subscription_plans table - align with SubscriptionPlan model
    # Drop index
    op.drop_index(op.f('ix_subscription_plans_name'), table_name='subscription_plans')
    # Drop columns
    op.drop_column('subscription_plans', 'name')
    op.drop_column('subscription_plans', 'description')
    
    # Add new columns from the model
    # Check if columns already exist before adding them
    sub_columns = [col['name'] for col in inspector.get_columns('subscription_plans')]
    
    if 'code' not in sub_columns:
        op.add_column('subscription_plans', sa.Column('code', sa.String(length=100), nullable=False))
    if 'name_ar' not in sub_columns:
        op.add_column('subscription_plans', sa.Column('name_ar', sa.String(length=255), nullable=False))
    if 'max_users' not in sub_columns:
        op.add_column('subscription_plans', sa.Column('max_users', sa.Integer(), nullable=True))
    if 'max_active_files' not in sub_columns:
        op.add_column('subscription_plans', sa.Column('max_active_files', sa.Integer(), nullable=True))
    if 'is_active' not in sub_columns:
        op.add_column('subscription_plans', sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'))
    
    # Create correct indexes
    # Check if index already exists before creating it
    sub_indexes = inspector.get_indexes('subscription_plans')
    sub_index_names = [idx['name'] for idx in sub_indexes]
    
    if 'ix_subscription_plans_code' not in sub_index_names:
        op.create_index(op.f('ix_subscription_plans_code'), 'subscription_plans', ['code'], unique=False)
    # Create constraint
    op.create_unique_constraint('uq_subscription_plans_code', 'subscription_plans', ['code'])

    # 3. Fix organization_subscriptions table - align with OrganizationSubscription model
    # Drop index
    op.drop_index(op.f('ix_organization_subscriptions_organization_id'), table_name='organization_subscriptions')
    # Drop constraint
    op.drop_constraint('uq_organization_subscriptions_organization_id', 'organization_subscriptions', type_='unique')
    # Drop columns
    op.drop_column('organization_subscriptions', 'subscription_plan_id')
    op.drop_column('organization_subscriptions', 'started_at')
    
    # Add new columns from the model
    # Check if columns already exist before adding them
    org_sub_columns = [col['name'] for col in inspector.get_columns('organization_subscriptions')]
    
    if 'plan_id' not in org_sub_columns:
        op.add_column('organization_subscriptions', sa.Column('plan_id', sa.Integer(), nullable=True))
    if 'status' not in org_sub_columns:
        op.add_column('organization_subscriptions', sa.Column('status', sa.String(length=50), nullable=False, server_default='trial'))
    if 'start_date' not in org_sub_columns:
        op.add_column('organization_subscriptions', sa.Column('start_date', sa.Date(), nullable=True))
    if 'end_date' not in org_sub_columns:
        op.add_column('organization_subscriptions', sa.Column('end_date', sa.Date(), nullable=True))
    # Check if next_payment_date column already exists before adding it
    connection = op.get_bind()
    inspector = sa.inspect(connection)
    columns = [col['name'] for col in inspector.get_columns('organization_subscriptions')]
    if 'next_payment_date' not in columns:
        op.add_column('organization_subscriptions', sa.Column('next_payment_date', sa.Date(), nullable=True))
    # Check if is_entitled_to_service column already exists before adding it
    if 'is_entitled_to_service' not in columns:
        op.add_column('organization_subscriptions', sa.Column('is_entitled_to_service', sa.Boolean(), nullable=False, server_default='true'))
    
    # Create foreign key
    op.create_foreign_key('fk_organization_subscriptions_plan_id', 'organization_subscriptions', 'subscription_plans', ['plan_id'], ['id'])
    # Check if index already exists before creating it
    org_sub_indexes = inspector.get_indexes('organization_subscriptions')
    org_sub_index_names = [idx['name'] for idx in org_sub_indexes]
    
    if 'ix_organization_subscriptions_plan_id' not in org_sub_index_names:
        op.create_index(op.f('ix_organization_subscriptions_plan_id'), 'organization_subscriptions', ['plan_id'], unique=False)

    # 4. Add missing tables and columns for engagement_files
    # Add missing columns to engagement_files
    # Check if columns already exist before adding them
    engagement_columns = [col['name'] for col in inspector.get_columns('engagement_files')]
    
    if 'public_code' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('public_code', sa.String(length=50), nullable=True))
    if 'client_id' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('client_id', sa.Integer(), nullable=True))
    if 'report_language' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('report_language', sa.String(length=20), nullable=False, server_default='ar'))
    if 'system_language' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('system_language', sa.String(length=20), nullable=False, server_default='ar'))
    if 'country_code' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('country_code', sa.String(length=10), nullable=False, server_default='SA'))
    if 'reporting_framework' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('reporting_framework', sa.String(length=50), nullable=False, server_default='SOCPA_IFRS'))
    if 'tax_profile' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('tax_profile', sa.String(length=50), nullable=False, server_default='zakat'))
    # Add remaining columns with existence checks
    if 'retained_earnings_method' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('retained_earnings_method', sa.String(length=100), nullable=False, server_default='after_zakat_direct'))
    if 'zakat_period_mode' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('zakat_period_mode', sa.String(length=30), nullable=False, server_default='normal'))
    if 'zakat_period_start_override' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('zakat_period_start_override', sa.Date(), nullable=True))
    if 'external_system' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('external_system', sa.String(length=50), nullable=True))
    if 'external_reference_type' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('external_reference_type', sa.String(length=50), nullable=True))
    if 'external_reference_id' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('external_reference_id', sa.String(length=255), nullable=True))
    if 'external_service_type' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('external_service_type', sa.String(length=100), nullable=True))
    if 'external_sync_status' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('external_sync_status', sa.String(length=50), nullable=True))
    if 'external_last_sync_at' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('external_last_sync_at', sa.DateTime(), nullable=True))
    if 'progress_percent' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('progress_percent', sa.Integer(), nullable=True))
    # Add remaining columns with existence checks
    if 'external_reference' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('external_reference', sa.String(length=255), nullable=True))
    if 'reviewer_name' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('reviewer_name', sa.String(length=255), nullable=True))
    if 'audit_manager_name' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('audit_manager_name', sa.String(length=255), nullable=True))
    if 'notes_summary' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('notes_summary', sa.Text(), nullable=True))
    if 'partner_entries_json' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('partner_entries_json', sa.Text(), nullable=True))
    if 'owner_team_id' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('owner_team_id', sa.Integer(), nullable=True))
    
    # Add trial balance related columns with existence checks
    if 'trial_balance_original_name' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('trial_balance_original_name', sa.String(length=255), nullable=True))
    if 'trial_balance_stored_name' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('trial_balance_stored_name', sa.String(length=255), nullable=True))
    if 'trial_balance_uploaded_at' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('trial_balance_uploaded_at', sa.DateTime(), nullable=True))
    if 'trial_balance_note' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('trial_balance_note', sa.Text(), nullable=True))
    if 'trial_balance_selected_sheet' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('trial_balance_selected_sheet', sa.String(length=255), nullable=True))
    if 'trial_balance_header_row_index' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('trial_balance_header_row_index', sa.Integer(), nullable=True))
    if 'trial_balance_mapping_json' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('trial_balance_mapping_json', sa.Text(), nullable=True))
    if 'trial_balance_row_decisions_json' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('trial_balance_row_decisions_json', sa.Text(), nullable=True))
    # Add remaining trial balance columns with existence checks
    if 'trial_balance_account_tabs_json' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('trial_balance_account_tabs_json', sa.Text(), nullable=True))
    if 'trial_balance_manual_rows_json' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('trial_balance_manual_rows_json', sa.Text(), nullable=True))
    if 'show_comparative_columns' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('show_comparative_columns', sa.Boolean(), nullable=False, server_default='false'))
    if 'trial_balance_archive_status' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('trial_balance_archive_status', sa.String(length=50), nullable=True))
    if 'trial_balance_archived_at' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('trial_balance_archived_at', sa.DateTime(), nullable=True))
    if 'trial_balance_archive_manifest_name' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('trial_balance_archive_manifest_name', sa.String(length=255), nullable=True))
    if 'trial_balance_final_json_name' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('trial_balance_final_json_name', sa.String(length=255), nullable=True))
    if 'trial_balance_supporting_archive_name' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('trial_balance_supporting_archive_name', sa.String(length=255), nullable=True))
    if 'trial_balance_retained_versions_count' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('trial_balance_retained_versions_count', sa.Integer(), nullable=True))
    if 'trial_balance_standardized_excel_name' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('trial_balance_standardized_excel_name', sa.String(length=255), nullable=True))
    # Add remaining trial balance columns with existence checks
    if 'trial_balance_standardized_generated_at' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('trial_balance_standardized_generated_at', sa.DateTime(), nullable=True))
    if 'trial_balance_validation_json' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('trial_balance_validation_json', sa.Text(), nullable=True))
    
    # Add review related columns with existence checks
    if 'review_materiality_json' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('review_materiality_json', sa.Text(), nullable=True))
    if 'review_scope_json' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('review_scope_json', sa.Text(), nullable=True))
    if 'review_notes_json' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('review_notes_json', sa.Text(), nullable=True))
    if 'review_documents_json' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('review_documents_json', sa.Text(), nullable=True))
    if 'working_adjustments_json' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('working_adjustments_json', sa.Text(), nullable=True))
    if 'working_adjustments_updated_at' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('working_adjustments_updated_at', sa.DateTime(), nullable=True))
    if 'working_adjustments_counter' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('working_adjustments_counter', sa.Integer(), nullable=True))
    if 'review_transitioned_at' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('review_transitioned_at', sa.DateTime(), nullable=True))
    if 'review_transitioned_by_user_id' not in engagement_columns:
        op.add_column('engagement_files', sa.Column('review_transitioned_by_user_id', sa.Integer(), nullable=True))
    
        
    # Check if indexes already exist before creating them for engagement_files
    engagement_indexes = inspector.get_indexes('engagement_files')
    engagement_index_names = [idx['name'] for idx in engagement_indexes]
    
    if 'ix_engagement_files_public_code' not in engagement_index_names:
        op.create_index(op.f('ix_engagement_files_public_code'), 'engagement_files', ['public_code'], unique=False)
    if 'ix_engagement_files_client_id' not in engagement_index_names:
        op.create_index(op.f('ix_engagement_files_client_id'), 'engagement_files', ['client_id'], unique=False)
    if 'ix_engagement_files_owner_team_id' not in engagement_index_names:
        op.create_index(op.f('ix_engagement_files_owner_team_id'), 'engagement_files', ['owner_team_id'], unique=False)
    if 'ix_engagement_files_review_transitioned_by_user_id' not in engagement_index_names:
        op.create_index(op.f('ix_engagement_files_review_transitioned_by_user_id'), 'engagement_files', ['review_transitioned_by_user_id'], unique=False)
    
    # Create constraint
    op.create_unique_constraint('uq_engagement_files_public_code', 'engagement_files', ['public_code'])

    # 5. Create clients table (needed before engagement_files foreign keys)
    op.create_table('clients',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('public_code', sa.String(length=50), nullable=True),
        sa.Column('organization_id', sa.Integer(), nullable=True),
        sa.Column('name_ar', sa.String(length=255), nullable=False),
        sa.Column('name_en', sa.String(length=255), nullable=True),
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
        sa.Column('authorized_signatory_name', sa.String(length=255), nullable=True),
        sa.Column('authorized_signatory_title', sa.String(length=255), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['organization_id'], ['organizations.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('public_code', name='uq_clients_public_code')
    )
    op.create_index(op.f('ix_clients_public_code'), 'clients', ['public_code'], unique=False)
    op.create_index(op.f('ix_clients_organization_id'), 'clients', ['organization_id'], unique=False)

    # Create foreign keys for engagement_files now that all referenced tables exist
    op.create_foreign_key('fk_engagement_files_client_id', 'engagement_files', 'clients', ['client_id'], ['id'])
    op.create_foreign_key('fk_engagement_files_owner_team_id', 'engagement_files', 'audit_teams', ['owner_team_id'], ['id'])
    op.create_foreign_key('fk_engagement_files_review_transitioned_by_user_id', 'engagement_files', 'users', ['review_transitioned_by_user_id'], ['id'])

    # 7. Create missing tables for file workflow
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
    op.create_index(op.f('ix_file_workflow_transitions_approved_by_user_id'), 'file_workflow_transitions', ['approved_by_user_id'], unique=False)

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
        sa.ForeignKeyConstraint(['file_id'], ['engagement_files.id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['team_id'], ['audit_teams.id'], ),
        sa.ForeignKeyConstraint(['assigned_by_user_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['unassigned_by_user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('file_id', 'user_id', 'role', name='uq_file_assignments_file_user_role')
    )
    op.create_index(op.f('ix_file_assignments_file_id'), 'file_assignments', ['file_id'], unique=False)
    op.create_index(op.f('ix_file_assignments_user_id'), 'file_assignments', ['user_id'], unique=False)
    op.create_index(op.f('ix_file_assignments_team_id'), 'file_assignments', ['team_id'], unique=False)
    op.create_index(op.f('ix_file_assignments_assigned_by_user_id'), 'file_assignments', ['assigned_by_user_id'], unique=False)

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
    op.create_index(op.f('ix_file_contexts_file_id'), 'file_contexts', ['file_id'], unique=False)
    op.create_index(op.f('ix_file_contexts_locked_by_user_id'), 'file_contexts', ['locked_by_user_id'], unique=False)


def downgrade() -> None:
    # Drop tables in reverse order - use proper existence checks
    connection = op.get_bind()
    inspector = sa.inspect(connection)
    existing_tables = inspector.get_table_names()
    
    # First, drop foreign key constraints from engagement_files before dropping clients
    if 'engagement_files' in existing_tables:
        # Drop indexes first
        engagement_indexes = inspector.get_indexes('engagement_files')
        engagement_index_names = [idx['name'] for idx in engagement_indexes]
        
        if 'ix_engagement_files_review_transitioned_by_user_id' in engagement_index_names:
            op.drop_index(op.f('ix_engagement_files_review_transitioned_by_user_id'), table_name='engagement_files')
        if 'ix_engagement_files_owner_team_id' in engagement_index_names:
            op.drop_index(op.f('ix_engagement_files_owner_team_id'), table_name='engagement_files')
        if 'ix_engagement_files_client_id' in engagement_index_names:
            op.drop_index(op.f('ix_engagement_files_client_id'), table_name='engagement_files')
        if 'ix_engagement_files_public_code' in engagement_index_names:
            op.drop_index(op.f('ix_engagement_files_public_code'), table_name='engagement_files')
        
        # Drop constraints properly for PostgreSQL - this must happen BEFORE dropping clients
        try:
            op.drop_constraint('uq_engagement_files_public_code', 'engagement_files', type_='unique')
        except sa.exc.NoSuchTableError:
            pass
        try:
            op.drop_constraint('fk_engagement_files_review_transitioned_by_user_id', 'engagement_files', type_='foreignkey')
        except sa.exc.NoSuchTableError:
            pass
        try:
            op.drop_constraint('fk_engagement_files_owner_team_id', 'engagement_files', type_='foreignkey')
        except sa.exc.NoSuchTableError:
            pass
        try:
            op.drop_constraint('fk_engagement_files_client_id', 'engagement_files', type_='foreignkey')
        except sa.exc.NoSuchTableError:
            pass
    
    # Now drop tables in correct dependency order
    if 'file_contexts' in existing_tables:
        op.drop_table('file_contexts')
    if 'file_assignments' in existing_tables:
        op.drop_table('file_assignments')
    if 'file_workflow_transitions' in existing_tables:
        op.drop_table('file_workflow_transitions')
    if 'file_workflow_states' in existing_tables:
        op.drop_table('file_workflow_states')
    if 'clients' in existing_tables:
        op.drop_table('clients')
    
    # Continue with engagement_files column cleanup
    if 'engagement_files' in existing_tables:
        engagement_columns = [col['name'] for col in inspector.get_columns('engagement_files')]
        columns_to_drop = [
            'review_transitioned_by_user_id', 'working_adjustments_counter', 'working_adjustments_updated_at',
            'working_adjustments_json', 'review_documents_json', 'review_notes_json', 'review_scope_json',
            'review_materiality_json', 'trial_balance_validation_json', 'trial_balance_standardized_generated_at',
            'trial_balance_standardized_excel_name', 'trial_balance_retained_versions_count',
            'trial_balance_supporting_archive_name', 'trial_balance_final_json_name',
            'trial_balance_archive_manifest_name', 'trial_balance_archived_at', 'trial_balance_archive_status',
            'trial_balance_manual_rows_json', 'trial_balance_account_tabs_json', 'trial_balance_row_decisions_json',
            'trial_balance_mapping_json', 'trial_balance_header_row_index', 'trial_balance_selected_sheet',
            'trial_balance_note', 'trial_balance_uploaded_at', 'trial_balance_stored_name',
            'trial_balance_original_name', 'owner_team_id', 'external_reference', 'review_transitioned_at',
            'external_last_sync_at', 'external_sync_status', 'external_service_type', 'external_reference_id',
            'external_reference_type', 'external_system', 'zakat_period_start_override', 'zakat_period_mode',
            'retained_earnings_method', 'tax_profile', 'reporting_framework', 'country_code',
            'system_language', 'report_language', 'client_id', 'progress_percent', 'audit_manager_name',
            'reviewer_name', 'partner_entries_json', 'notes_summary'
        ]
        
        for column in columns_to_drop:
            if column in engagement_columns:
                try:
                    op.drop_column('engagement_files', column)
                except sa.exc.NoSuchTableError:
                    pass
    
    # Fix organization_subscriptions table
    if 'organization_subscriptions' in existing_tables:
        org_sub_indexes = inspector.get_indexes('organization_subscriptions')
        org_sub_index_names = [idx['name'] for idx in org_sub_indexes]
        
        if 'ix_organization_subscriptions_plan_id' in org_sub_index_names:
            op.drop_index(op.f('ix_organization_subscriptions_plan_id'), table_name='organization_subscriptions')
        
        # Drop constraint
        try:
            op.drop_constraint('fk_organization_subscriptions_plan_id', 'organization_subscriptions', type_='foreignkey')
        except sa.exc.NoSuchTableError:
            pass
        
        # Drop columns that were added in upgrade
        org_sub_columns = [col['name'] for col in inspector.get_columns('organization_subscriptions')]
        columns_to_drop = ['is_entitled_to_service', 'next_payment_date', 'end_date', 'start_date', 'status', 'plan_id']
        
        for column in columns_to_drop:
            if column in org_sub_columns:
                try:
                    op.drop_column('organization_subscriptions', column)
                except sa.exc.NoSuchTableError:
                    pass
        
        # Add back the original columns
        if 'started_at' not in org_sub_columns:
            op.add_column('organization_subscriptions', sa.Column('started_at', sa.Date(), nullable=True))
        if 'subscription_plan_id' not in org_sub_columns:
            op.add_column('organization_subscriptions', sa.Column('subscription_plan_id', sa.Integer(), nullable=True))
    # Create foreign key and index only if table exists
    if 'organization_subscriptions' in existing_tables:
        op.create_foreign_key('fk_organization_subscriptions_subscription_plan_id', 'organization_subscriptions', 'subscription_plans', ['subscription_plan_id'], ['id'])
        op.create_index(op.f('ix_organization_subscriptions_organization_id'), 'organization_subscriptions', ['organization_id'], unique=True)
        op.create_unique_constraint('uq_organization_subscriptions_organization_id', 'organization_subscriptions', ['organization_id'])
    
    # Fix subscription_plans table
    if 'subscription_plans' in existing_tables:
        sub_indexes = inspector.get_indexes('subscription_plans')
        sub_index_names = [idx['name'] for idx in sub_indexes]
        
        if 'ix_subscription_plans_code' in sub_index_names:
            op.drop_index(op.f('ix_subscription_plans_code'), table_name='subscription_plans')
        
        # Drop constraint
        try:
            op.drop_constraint('uq_subscription_plans_code', 'subscription_plans', type_='unique')
        except sa.exc.NoSuchTableError:
            pass
        
        # Drop columns that were added in upgrade
        subscription_plans_columns = [col['name'] for col in inspector.get_columns('subscription_plans')]
        columns_to_drop = ['is_active', 'max_active_files', 'max_users', 'name_ar', 'code']
        
        for column in columns_to_drop:
            if column in subscription_plans_columns:
                try:
                    op.drop_column('subscription_plans', column)
                except sa.exc.NoSuchTableError:
                    pass
        
        # Add back the original columns
        if 'description' not in subscription_plans_columns:
            op.add_column('subscription_plans', sa.Column('description', sa.Text(), nullable=True))
        if 'name' not in subscription_plans_columns:
            op.add_column('subscription_plans', sa.Column('name', sa.String(length=100), nullable=True))
        
        op.create_index(op.f('ix_subscription_plans_name'), 'subscription_plans', ['name'], unique=True)
    
    # Fix organizations table
    if 'organizations' in existing_tables:
        org_indexes = inspector.get_indexes('organizations')
        org_index_names = [idx['name'] for idx in org_indexes]
        
        if 'ix_organizations_code' in org_index_names:
            op.drop_index(op.f('ix_organizations_code'), table_name='organizations')
        
        # Drop constraint
        try:
            op.drop_constraint('uq_organizations_code', 'organizations', type_='unique')
        except sa.exc.NoSuchTableError:
            pass
        
        # Drop columns that were added in upgrade
        org_columns = [col['name'] for col in inspector.get_columns('organizations')]
        columns_to_drop = ['name_ar', 'code']
        
        for column in columns_to_drop:
            if column in org_columns:
                try:
                    op.drop_column('organizations', column)
                except sa.exc.NoSuchTableError:
                    pass
    
    # Add back old columns only if organizations table exists
    if 'organizations' in existing_tables:
        old_columns = [
            ('is_verified', sa.Boolean(), False),
            ('notes', sa.Text(), True),
            ('establishment_date', sa.DateTime(), True),
            ('industry_sector', sa.String(length=100), True),
            ('legal_form', sa.String(length=100), True),
            ('official_seal_url', sa.String(length=500), True),
            ('authorized_signatory_signature_url', sa.String(length=500), True),
            ('authorized_signatory_title', sa.String(length=255), True),
            ('authorized_signatory_name', sa.String(length=255), True),
            ('secondary_color', sa.String(length=7), True),
            ('primary_color', sa.String(length=7), True),
            ('logo_url', sa.String(length=500), True),
            ('website', sa.String(length=255), True),
            ('email', sa.String(length=255), True),
            ('fax', sa.String(length=50), True),
            ('phone', sa.String(length=50), True),
            ('country', sa.String(length=100), True),
            ('city', sa.String(length=100), True),
            ('address_line2', sa.String(length=255), True),
            ('address_line1', sa.String(length=255), True),
            ('tax_id', sa.String(length=100), True),
            ('commercial_register_no', sa.String(length=100), True),
            ('name', sa.String(length=255), False)
        ]
        
        # Get current columns to avoid adding duplicates
        org_columns = [col['name'] for col in inspector.get_columns('organizations')]
        
        for column_name, column_type, nullable_value in old_columns:
            if column_name not in org_columns:
                try:
                    op.add_column('organizations', sa.Column(column_name, column_type, nullable=nullable_value))
                except sa.exc.NoSuchTableError:
                    pass
        
        # Create indexes only if they don't exist
        org_indexes = inspector.get_indexes('organizations')
        org_index_names = [idx['name'] for idx in org_indexes]
        
        if 'ix_organizations_tax_id' not in org_index_names:
            op.create_index(op.f('ix_organizations_tax_id'), 'organizations', ['tax_id'], unique=False)
        if 'ix_organizations_commercial_register_no' not in org_index_names:
            op.create_index(op.f('ix_organizations_commercial_register_no'), 'organizations', ['commercial_register_no'], unique=False)
