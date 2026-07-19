"""008_fix_remaining_schema_mismatches

Revision ID: 008_fix_remaining_mismatches
Revises: e70d0b53dce6
Create Date: 2026-04-17 23:10:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '008_fix_remaining_mismatches'
down_revision = 'e70d0b53dce6'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 1. Add missing columns to existing standardized_account_memories table (plural)
    # Use direct SQL to avoid inspector issues in transactions
    op.execute("""
        DO $$ 
        BEGIN
            -- Add client_id if not exists
            IF NOT EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name = 'standardized_account_memories' 
                AND column_name = 'client_id'
            ) THEN
                ALTER TABLE standardized_account_memories ADD COLUMN client_id INTEGER;
            END IF;
            
            -- Add file_id if not exists
            IF NOT EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name = 'standardized_account_memories' 
                AND column_name = 'file_id'
            ) THEN
                ALTER TABLE standardized_account_memories ADD COLUMN file_id INTEGER;
            END IF;
            
            -- Add trial_balance_version_id if not exists
            IF NOT EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name = 'standardized_account_memories' 
                AND column_name = 'trial_balance_version_id'
            ) THEN
                ALTER TABLE standardized_account_memories ADD COLUMN trial_balance_version_id INTEGER;
            END IF;
            
            -- Add source_json_name if not exists
            IF NOT EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name = 'standardized_account_memories' 
                AND column_name = 'source_json_name'
            ) THEN
                ALTER TABLE standardized_account_memories ADD COLUMN source_json_name VARCHAR(255);
            END IF;
            
            -- Add account_name_sample if not exists
            IF NOT EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name = 'standardized_account_memories' 
                AND column_name = 'account_name_sample'
            ) THEN
                ALTER TABLE standardized_account_memories ADD COLUMN account_name_sample VARCHAR(255);
            END IF;
            
            -- Add account_code_sample if not exists
            IF NOT EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name = 'standardized_account_memories' 
                AND column_name = 'account_code_sample'
            ) THEN
                ALTER TABLE standardized_account_memories ADD COLUMN account_code_sample VARCHAR(100);
            END IF;
            
            -- Add normalized_account_name if not exists
            IF NOT EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name = 'standardized_account_memories' 
                AND column_name = 'normalized_account_name'
            ) THEN
                ALTER TABLE standardized_account_memories ADD COLUMN normalized_account_name VARCHAR(255) NOT NULL DEFAULT '';
            END IF;
            
            -- Add statement_tab if not exists
            IF NOT EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name = 'standardized_account_memories' 
                AND column_name = 'statement_tab'
            ) THEN
                ALTER TABLE standardized_account_memories ADD COLUMN statement_tab VARCHAR(100) NOT NULL DEFAULT 'غير مبوب';
            END IF;
            
            -- Add main_tab if not exists
            IF NOT EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name = 'standardized_account_memories' 
                AND column_name = 'main_tab'
            ) THEN
                ALTER TABLE standardized_account_memories ADD COLUMN main_tab VARCHAR(100) NOT NULL DEFAULT '';
            END IF;
            
            -- Add sub_tab if not exists
            IF NOT EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name = 'standardized_account_memories' 
                AND column_name = 'sub_tab'
            ) THEN
                ALTER TABLE standardized_account_memories ADD COLUMN sub_tab VARCHAR(100) NOT NULL DEFAULT '';
            END IF;
            
            -- Add detail_tab if not exists
            IF NOT EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name = 'standardized_account_memories' 
                AND column_name = 'detail_tab'
            ) THEN
                ALTER TABLE standardized_account_memories ADD COLUMN detail_tab VARCHAR(100) NOT NULL DEFAULT 'غير محدد';
            END IF;
            
            -- Add classification_path_id if not exists
            IF NOT EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name = 'standardized_account_memories' 
                AND column_name = 'classification_path_id'
            ) THEN
                ALTER TABLE standardized_account_memories ADD COLUMN classification_path_id INTEGER;
            END IF;
            
            -- Add is_confirmed if not exists
            IF NOT EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name = 'standardized_account_memories' 
                AND column_name = 'is_confirmed'
            ) THEN
                ALTER TABLE standardized_account_memories ADD COLUMN is_confirmed BOOLEAN NOT NULL DEFAULT TRUE;
            END IF;
            
            -- Add usage_count if not exists
            IF NOT EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name = 'standardized_account_memories' 
                AND column_name = 'usage_count'
            ) THEN
                ALTER TABLE standardized_account_memories ADD COLUMN usage_count INTEGER NOT NULL DEFAULT 0;
            END IF;
            
            -- Add accepted_count if not exists
            IF NOT EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name = 'standardized_account_memories' 
                AND column_name = 'accepted_count'
            ) THEN
                ALTER TABLE standardized_account_memories ADD COLUMN accepted_count INTEGER NOT NULL DEFAULT 0;
            END IF;
            
            -- Add corrected_count if not exists
            IF NOT EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name = 'standardized_account_memories' 
                AND column_name = 'corrected_count'
            ) THEN
                ALTER TABLE standardized_account_memories ADD COLUMN corrected_count INTEGER NOT NULL DEFAULT 0;
            END IF;
            
            -- Add row_snapshot_json if not exists
            IF NOT EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name = 'standardized_account_memories' 
                AND column_name = 'row_snapshot_json'
            ) THEN
                ALTER TABLE standardized_account_memories ADD COLUMN row_snapshot_json TEXT;
            END IF;
        END $$;
    """)

    # 2. Add missing columns to existing classification_memories table (plural)
    op.execute("""
        DO $$ 
            BEGIN
                -- Add public_code if not exists
                IF NOT EXISTS (
                    SELECT 1 FROM information_schema.columns 
                    WHERE table_name = 'classification_memories' 
                    AND column_name = 'public_code'
                ) THEN
                    ALTER TABLE classification_memories ADD COLUMN public_code VARCHAR(50);
                END IF;
                
                -- Add normalized_account_name if not exists
                IF NOT EXISTS (
                    SELECT 1 FROM information_schema.columns 
                    WHERE table_name = 'classification_memories' 
                    AND column_name = 'normalized_account_name'
                ) THEN
                    ALTER TABLE classification_memories ADD COLUMN normalized_account_name VARCHAR(255) NOT NULL DEFAULT '';
                END IF;
                
                -- Add classification_path_id if not exists
                IF NOT EXISTS (
                    SELECT 1 FROM information_schema.columns 
                    WHERE table_name = 'classification_memories' 
                    AND column_name = 'classification_path_id'
                ) THEN
                    ALTER TABLE classification_memories ADD COLUMN classification_path_id INTEGER;
                END IF;
                
                -- Add account_name_sample if not exists
                IF NOT EXISTS (
                    SELECT 1 FROM information_schema.columns 
                    WHERE table_name = 'classification_memories' 
                    AND column_name = 'account_name_sample'
                ) THEN
                    ALTER TABLE classification_memories ADD COLUMN account_name_sample VARCHAR(255);
                END IF;
                
                -- Add main_tab if not exists
                IF NOT EXISTS (
                    SELECT 1 FROM information_schema.columns 
                    WHERE table_name = 'classification_memories' 
                    AND column_name = 'main_tab'
                ) THEN
                    ALTER TABLE classification_memories ADD COLUMN main_tab VARCHAR(100) NOT NULL DEFAULT '';
                END IF;
                
                -- Add sub_tab if not exists
                IF NOT EXISTS (
                    SELECT 1 FROM information_schema.columns 
                    WHERE table_name = 'classification_memories' 
                    AND column_name = 'sub_tab'
                ) THEN
                    ALTER TABLE classification_memories ADD COLUMN sub_tab VARCHAR(100) NOT NULL DEFAULT '';
                END IF;
                
                -- Add detail_tab if not exists
                IF NOT EXISTS (
                    SELECT 1 FROM information_schema.columns 
                    WHERE table_name = 'classification_memories' 
                    AND column_name = 'detail_tab'
                ) THEN
                    ALTER TABLE classification_memories ADD COLUMN detail_tab VARCHAR(100) NOT NULL DEFAULT 'غير محدد';
                END IF;
                
                -- Add client_id if not exists
                IF NOT EXISTS (
                    SELECT 1 FROM information_schema.columns 
                    WHERE table_name = 'classification_memories' 
                    AND column_name = 'client_id'
                ) THEN
                    ALTER TABLE classification_memories ADD COLUMN client_id INTEGER;
                END IF;
                
                -- Add usage_count if not exists
                IF NOT EXISTS (
                    SELECT 1 FROM information_schema.columns 
                    WHERE table_name = 'classification_memories' 
                    AND column_name = 'usage_count'
                ) THEN
                    ALTER TABLE classification_memories ADD COLUMN usage_count INTEGER NOT NULL DEFAULT 0;
                END IF;
                
                -- Add accepted_count if not exists
                IF NOT EXISTS (
                    SELECT 1 FROM information_schema.columns 
                    WHERE table_name = 'classification_memories' 
                    AND column_name = 'accepted_count'
                ) THEN
                    ALTER TABLE classification_memories ADD COLUMN accepted_count INTEGER NOT NULL DEFAULT 0;
                END IF;
                
                -- Add corrected_count if not exists
                IF NOT EXISTS (
                    SELECT 1 FROM information_schema.columns 
                    WHERE table_name = 'classification_memories' 
                    AND column_name = 'corrected_count'
                ) THEN
                    ALTER TABLE classification_memories ADD COLUMN corrected_count INTEGER NOT NULL DEFAULT 0;
                END IF;
            END $$;
    """)

    # 3. Add missing audit_team_id column to clients table if it doesn't exist
    op.execute("""
        DO $$ 
            BEGIN
                -- Add audit_team_id if not exists
                IF NOT EXISTS (
                    SELECT 1 FROM information_schema.columns 
                    WHERE table_name = 'clients' 
                    AND column_name = 'audit_team_id'
                ) THEN
                    ALTER TABLE clients ADD COLUMN audit_team_id INTEGER;
                END IF;
            END $$;
    """)
    
    # 4. Add missing foreign key constraint for clients.audit_team_id -> audit_teams.id
    op.execute("""
        DO $$ 
            BEGIN
                -- Add foreign key constraint if not exists
                IF NOT EXISTS (
                    SELECT 1 FROM information_schema.table_constraints 
                    WHERE table_name = 'clients' 
                    AND constraint_name = 'fk_clients_audit_team_id'
                    AND constraint_type = 'FOREIGN KEY'
                ) THEN
                    ALTER TABLE clients ADD CONSTRAINT fk_clients_audit_team_id 
                    FOREIGN KEY (audit_team_id) REFERENCES audit_teams(id);
                END IF;
            END $$;
    """)

    # 5. Add missing foreign key constraints for standardized_account_memories
    op.execute("""
        DO $$ 
            BEGIN
                -- Add fk_standardized_account_memories_client_id if not exists
                IF NOT EXISTS (
                    SELECT 1 FROM information_schema.table_constraints 
                    WHERE table_name = 'standardized_account_memories' 
                    AND constraint_name = 'fk_standardized_account_memories_client_id'
                    AND constraint_type = 'FOREIGN KEY'
                ) THEN
                    ALTER TABLE standardized_account_memories ADD CONSTRAINT fk_standardized_account_memories_client_id 
                    FOREIGN KEY (client_id) REFERENCES clients(id);
                END IF;
                
                -- Add fk_standardized_account_memories_file_id if not exists
                IF NOT EXISTS (
                    SELECT 1 FROM information_schema.table_constraints 
                    WHERE table_name = 'standardized_account_memories' 
                    AND constraint_name = 'fk_standardized_account_memories_file_id'
                    AND constraint_type = 'FOREIGN KEY'
                ) THEN
                    ALTER TABLE standardized_account_memories ADD CONSTRAINT fk_standardized_account_memories_file_id 
                    FOREIGN KEY (file_id) REFERENCES engagement_files(id);
                END IF;
                
                -- Add fk_standardized_account_memories_trial_balance_version_id if not exists
                IF NOT EXISTS (
                    SELECT 1 FROM information_schema.table_constraints 
                    WHERE table_name = 'standardized_account_memories' 
                    AND constraint_name = 'fk_standardized_account_memories_trial_balance_version_id'
                    AND constraint_type = 'FOREIGN KEY'
                ) THEN
                    ALTER TABLE standardized_account_memories ADD CONSTRAINT fk_standardized_account_memories_trial_balance_version_id 
                    FOREIGN KEY (trial_balance_version_id) REFERENCES trial_balance_versions(id);
                END IF;
                
                -- Add fk_standardized_account_memories_classification_path_id if not exists
                IF NOT EXISTS (
                    SELECT 1 FROM information_schema.table_constraints 
                    WHERE table_name = 'standardized_account_memories' 
                    AND constraint_name = 'fk_standardized_account_memories_classification_path_id'
                    AND constraint_type = 'FOREIGN KEY'
                ) THEN
                    ALTER TABLE standardized_account_memories ADD CONSTRAINT fk_standardized_account_memories_classification_path_id 
                    FOREIGN KEY (classification_path_id) REFERENCES classification_paths(id);
                END IF;
            END $$;
    """)

    # 6. Add missing foreign key constraints for classification_memories
    op.execute("""
        DO $$ 
            BEGIN
                -- Add fk_classification_memories_classification_path_id if not exists
                IF NOT EXISTS (
                    SELECT 1 FROM information_schema.table_constraints 
                    WHERE table_name = 'classification_memories' 
                    AND constraint_name = 'fk_classification_memories_classification_path_id'
                    AND constraint_type = 'FOREIGN KEY'
                ) THEN
                    ALTER TABLE classification_memories ADD CONSTRAINT fk_classification_memories_classification_path_id 
                    FOREIGN KEY (classification_path_id) REFERENCES classification_paths(id);
                END IF;
                
                -- Add fk_classification_memories_client_id if not exists
                IF NOT EXISTS (
                    SELECT 1 FROM information_schema.table_constraints 
                    WHERE table_name = 'classification_memories' 
                    AND constraint_name = 'fk_classification_memories_client_id'
                    AND constraint_type = 'FOREIGN KEY'
                ) THEN
                    ALTER TABLE classification_memories ADD CONSTRAINT fk_classification_memories_client_id 
                    FOREIGN KEY (client_id) REFERENCES clients(id);
                END IF;
            END $$;
    """)

    # 7. Add missing index for organizations.code
    op.execute("""
        DO $$ 
            BEGIN
                -- Add index if not exists
                IF NOT EXISTS (
                    SELECT 1 FROM pg_indexes 
                    WHERE tablename = 'organizations' 
                    AND indexname = 'ix_organizations_code'
                ) THEN
                    CREATE INDEX ix_organizations_code ON organizations(code);
                END IF;
            END $$;
    """)

    # 8. Create missing indexes for standardized_account_memories
    op.execute("""
        DO $$ 
            BEGIN
                -- Add ix_standardized_account_memories_client_id if not exists
                IF NOT EXISTS (
                    SELECT 1 FROM pg_indexes 
                    WHERE tablename = 'standardized_account_memories' 
                    AND indexname = 'ix_standardized_account_memories_client_id'
                ) THEN
                    CREATE INDEX ix_standardized_account_memories_client_id ON standardized_account_memories(client_id);
                END IF;
                
                -- Add ix_standardized_account_memories_file_id if not exists
                IF NOT EXISTS (
                    SELECT 1 FROM pg_indexes 
                    WHERE tablename = 'standardized_account_memories' 
                    AND indexname = 'ix_standardized_account_memories_file_id'
                ) THEN
                    CREATE INDEX ix_standardized_account_memories_file_id ON standardized_account_memories(file_id);
                END IF;
                
                -- Add ix_standardized_account_memories_trial_balance_version_id if not exists
                IF NOT EXISTS (
                    SELECT 1 FROM pg_indexes 
                    WHERE tablename = 'standardized_account_memories' 
                    AND indexname = 'ix_standardized_account_memories_trial_balance_version_id'
                ) THEN
                    CREATE INDEX ix_standardized_account_memories_trial_balance_version_id ON standardized_account_memories(trial_balance_version_id);
                END IF;
                
                -- Add ix_standardized_account_memories_classification_path_id if not exists
                IF NOT EXISTS (
                    SELECT 1 FROM pg_indexes 
                    WHERE tablename = 'standardized_account_memories' 
                    AND indexname = 'ix_standardized_account_memories_classification_path_id'
                ) THEN
                    CREATE INDEX ix_standardized_account_memories_classification_path_id ON standardized_account_memories(classification_path_id);
                END IF;
                
                -- Add ix_standardized_account_memories_normalized_account_name if not exists
                IF NOT EXISTS (
                    SELECT 1 FROM pg_indexes 
                    WHERE tablename = 'standardized_account_memories' 
                    AND indexname = 'ix_standardized_account_memories_normalized_account_name'
                ) THEN
                    CREATE INDEX ix_standardized_account_memories_normalized_account_name ON standardized_account_memories(normalized_account_name);
                END IF;
            END $$;
    """)

    # 9. Add missing columns to clients table that are in the model
    # Add unified_number column if it doesn't exist
    connection = op.get_bind()
    inspector = sa.inspect(connection)
    existing_columns = [col['name'] for col in inspector.get_columns('clients')]
    
    if 'unified_number' not in existing_columns:
        op.add_column('clients', sa.Column('unified_number', sa.String(length=50), nullable=True, server_default=''))
    
    if 'is_active' not in existing_columns:
        op.add_column('clients', sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'))
    
    # Add unique constraint for unified_number if not exists
    existing_constraints = inspector.get_unique_constraints('clients')
    constraint_names = [c['name'] for c in existing_constraints]
    
    if 'uq_clients_unified_number' not in constraint_names:
        op.create_unique_constraint('uq_clients_unified_number', 'clients', ['unified_number'])

    # 10. Drop extra columns from engagement_files table that are not in the model
    op.execute("""
        DO $$ 
            BEGIN
                -- Drop updated_by_user_id if exists (not in model)
                IF EXISTS (
                    SELECT 1 FROM information_schema.columns 
                    WHERE table_name = 'engagement_files' 
                    AND column_name = 'updated_by_user_id'
                ) THEN
                    ALTER TABLE engagement_files DROP COLUMN updated_by_user_id;
                END IF;
                
                -- Drop workflow_state if exists (not in model)
                IF EXISTS (
                    SELECT 1 FROM information_schema.columns 
                    WHERE table_name = 'engagement_files' 
                    AND column_name = 'workflow_state'
                ) THEN
                    ALTER TABLE engagement_files DROP COLUMN workflow_state;
                END IF;
            END $$;
    """)

    # 10. Create missing indexes for classification_memories
    op.execute("""
        DO $$ 
            BEGIN
                -- Add ix_classification_memories_public_code if not exists
                IF NOT EXISTS (
                    SELECT 1 FROM pg_indexes 
                    WHERE tablename = 'classification_memories' 
                    AND indexname = 'ix_classification_memories_public_code'
                ) THEN
                    CREATE INDEX ix_classification_memories_public_code ON classification_memories(public_code);
                END IF;
                
                -- Add ix_classification_memories_normalized_account_name if not exists
                IF NOT EXISTS (
                    SELECT 1 FROM pg_indexes 
                    WHERE tablename = 'classification_memories' 
                    AND indexname = 'ix_classification_memories_normalized_account_name'
                ) THEN
                    CREATE INDEX ix_classification_memories_normalized_account_name ON classification_memories(normalized_account_name);
                END IF;
                
                -- Add ix_classification_memories_classification_path_id if not exists
                IF NOT EXISTS (
                    SELECT 1 FROM pg_indexes 
                    WHERE tablename = 'classification_memories' 
                    AND indexname = 'ix_classification_memories_classification_path_id'
                ) THEN
                    CREATE INDEX ix_classification_memories_classification_path_id ON classification_memories(classification_path_id);
                END IF;
                
                -- Add ix_classification_memories_client_id if not exists
                IF NOT EXISTS (
                    SELECT 1 FROM pg_indexes 
                    WHERE tablename = 'classification_memories' 
                    AND indexname = 'ix_classification_memories_client_id'
                ) THEN
                    CREATE INDEX ix_classification_memories_client_id ON classification_memories(client_id);
                END IF;
            END $$;
    """)


def downgrade() -> None:
    # 1. Drop foreign key constraints for standardized_account_memories
    op.execute("""
        DO $$ 
        BEGIN
            -- Drop fk_standardized_account_memories_client_id if exists
            IF EXISTS (
                SELECT 1 FROM information_schema.table_constraints 
                WHERE table_name = 'standardized_account_memories' 
                AND constraint_name = 'fk_standardized_account_memories_client_id'
                AND constraint_type = 'FOREIGN KEY'
            ) THEN
                ALTER TABLE standardized_account_memories DROP CONSTRAINT fk_standardized_account_memories_client_id;
            END IF;
            
            -- Drop fk_standardized_account_memories_file_id if exists
            IF EXISTS (
                SELECT 1 FROM information_schema.table_constraints 
                WHERE table_name = 'standardized_account_memories' 
                AND constraint_name = 'fk_standardized_account_memories_file_id'
                AND constraint_type = 'FOREIGN KEY'
            ) THEN
                ALTER TABLE standardized_account_memories DROP CONSTRAINT fk_standardized_account_memories_file_id;
            END IF;
            
            -- Drop fk_standardized_account_memories_trial_balance_version_id if exists
            IF EXISTS (
                SELECT 1 FROM information_schema.table_constraints 
                WHERE table_name = 'standardized_account_memories' 
                AND constraint_name = 'fk_standardized_account_memories_trial_balance_version_id'
                AND constraint_type = 'FOREIGN KEY'
            ) THEN
                ALTER TABLE standardized_account_memories DROP CONSTRAINT fk_standardized_account_memories_trial_balance_version_id;
            END IF;
            
            -- Drop fk_standardized_account_memories_classification_path_id if exists
            IF EXISTS (
                SELECT 1 FROM information_schema.table_constraints 
                WHERE table_name = 'standardized_account_memories' 
                AND constraint_name = 'fk_standardized_account_memories_classification_path_id'
                AND constraint_type = 'FOREIGN KEY'
            ) THEN
                ALTER TABLE standardized_account_memories DROP CONSTRAINT fk_standardized_account_memories_classification_path_id;
            END IF;
        END $$;
    """)

    # 2. Drop foreign key constraints for classification_memories
    op.execute("""
        DO $$ 
        BEGIN
            -- Drop fk_classification_memories_classification_path_id if exists
            IF EXISTS (
                SELECT 1 FROM information_schema.table_constraints 
                WHERE table_name = 'classification_memories' 
                AND constraint_name = 'fk_classification_memories_classification_path_id'
                AND constraint_type = 'FOREIGN KEY'
            ) THEN
                ALTER TABLE classification_memories DROP CONSTRAINT fk_classification_memories_classification_path_id;
            END IF;
            
            -- Drop fk_classification_memories_client_id if exists
            IF EXISTS (
                SELECT 1 FROM information_schema.table_constraints 
                WHERE table_name = 'classification_memories' 
                AND constraint_name = 'fk_classification_memories_client_id'
                AND constraint_type = 'FOREIGN KEY'
            ) THEN
                ALTER TABLE classification_memories DROP CONSTRAINT fk_classification_memories_client_id;
            END IF;
        END $$;
    """)

    # 3. Drop foreign key constraint for clients
    op.execute("""
        DO $$ 
        BEGIN
            -- Drop fk_clients_audit_team_id if exists
            IF EXISTS (
                SELECT 1 FROM information_schema.table_constraints 
                WHERE table_name = 'clients' 
                AND constraint_name = 'fk_clients_audit_team_id'
                AND constraint_type = 'FOREIGN KEY'
            ) THEN
                ALTER TABLE clients DROP CONSTRAINT fk_clients_audit_team_id;
            END IF;
        END $$;
    """)
    
    # 4. Drop audit_team_id column from clients table
    op.execute("""
        DO $$ 
        BEGIN
            -- Drop audit_team_id if exists
            IF EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name = 'clients' 
                AND column_name = 'audit_team_id'
            ) THEN
                ALTER TABLE clients DROP COLUMN audit_team_id;
            END IF;
        END $$;
    """)
    
    # 5. Drop indexes for standardized_account_memories
    op.execute("""
        DO $$ 
        BEGIN
            -- Drop ix_standardized_account_memories_client_id if exists
            IF EXISTS (
                SELECT 1 FROM pg_indexes 
                WHERE tablename = 'standardized_account_memories' 
                AND indexname = 'ix_standardized_account_memories_client_id'
            ) THEN
                DROP INDEX ix_standardized_account_memories_client_id;
            END IF;
            
            -- Drop ix_standardized_account_memories_file_id if exists
            IF EXISTS (
                SELECT 1 FROM pg_indexes 
                WHERE tablename = 'standardized_account_memories' 
                AND indexname = 'ix_standardized_account_memories_file_id'
            ) THEN
                DROP INDEX ix_standardized_account_memories_file_id;
            END IF;
            
            -- Drop ix_standardized_account_memories_trial_balance_version_id if exists
            IF EXISTS (
                SELECT 1 FROM pg_indexes 
                WHERE tablename = 'standardized_account_memories' 
                AND indexname = 'ix_standardized_account_memories_trial_balance_version_id'
            ) THEN
                DROP INDEX ix_standardized_account_memories_trial_balance_version_id;
            END IF;
            
            -- Drop ix_standardized_account_memories_classification_path_id if exists
            IF EXISTS (
                SELECT 1 FROM pg_indexes 
                WHERE tablename = 'standardized_account_memories' 
                AND indexname = 'ix_standardized_account_memories_classification_path_id'
            ) THEN
                DROP INDEX ix_standardized_account_memories_classification_path_id;
            END IF;
            
            -- Drop ix_standardized_account_memories_normalized_account_name if exists
            IF EXISTS (
                SELECT 1 FROM pg_indexes 
                WHERE tablename = 'standardized_account_memories' 
                AND indexname = 'ix_standardized_account_memories_normalized_account_name'
            ) THEN
                DROP INDEX ix_standardized_account_memories_normalized_account_name;
            END IF;
        END $$;
    """)

    # 6. Drop indexes for classification_memories
    op.execute("""
        DO $$ 
        BEGIN
            -- Drop ix_classification_memories_public_code if exists
            IF EXISTS (
                SELECT 1 FROM pg_indexes 
                WHERE tablename = 'classification_memories' 
                AND indexname = 'ix_classification_memories_public_code'
            ) THEN
                DROP INDEX ix_classification_memories_public_code;
            END IF;
            
            -- Drop ix_classification_memories_normalized_account_name if exists
            IF EXISTS (
                SELECT 1 FROM pg_indexes 
                WHERE tablename = 'classification_memories' 
                AND indexname = 'ix_classification_memories_normalized_account_name'
            ) THEN
                DROP INDEX ix_classification_memories_normalized_account_name;
            END IF;
            
            -- Drop ix_classification_memories_classification_path_id if exists
            IF EXISTS (
                SELECT 1 FROM pg_indexes 
                WHERE tablename = 'classification_memories' 
                AND indexname = 'ix_classification_memories_classification_path_id'
            ) THEN
                DROP INDEX ix_classification_memories_classification_path_id;
            END IF;
            
            -- Drop ix_classification_memories_client_id if exists
            IF EXISTS (
                SELECT 1 FROM pg_indexes 
                WHERE tablename = 'classification_memories' 
                AND indexname = 'ix_classification_memories_client_id'
            ) THEN
                DROP INDEX ix_classification_memories_client_id;
            END IF;
        END $$;
    """)
    
    # 7. Drop index for organizations
    op.execute("""
        DO $$ 
        BEGIN
            -- Drop ix_organizations_code if exists
            IF EXISTS (
                SELECT 1 FROM pg_indexes 
                WHERE tablename = 'organizations' 
                AND indexname = 'ix_organizations_code'
            ) THEN
                DROP INDEX ix_organizations_code;
            END IF;
        END $$;
    """)
    
    # 8. Drop added columns from standardized_account_memories
    op.execute("""
        DO $$ 
        BEGIN
            -- Drop client_id if exists
            IF EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name = 'standardized_account_memories' 
                AND column_name = 'client_id'
            ) THEN
                ALTER TABLE standardized_account_memories DROP COLUMN client_id;
            END IF;
            
            -- Drop file_id if exists
            IF EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name = 'standardized_account_memories' 
                AND column_name = 'file_id'
            ) THEN
                ALTER TABLE standardized_account_memories DROP COLUMN file_id;
            END IF;
            
            -- Drop trial_balance_version_id if exists
            IF EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name = 'standardized_account_memories' 
                AND column_name = 'trial_balance_version_id'
            ) THEN
                ALTER TABLE standardized_account_memories DROP COLUMN trial_balance_version_id;
            END IF;
            
            -- Drop source_json_name if exists
            IF EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name = 'standardized_account_memories' 
                AND column_name = 'source_json_name'
            ) THEN
                ALTER TABLE standardized_account_memories DROP COLUMN source_json_name;
            END IF;
            
            -- Drop account_name_sample if exists
            IF EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name = 'standardized_account_memories' 
                AND column_name = 'account_name_sample'
            ) THEN
                ALTER TABLE standardized_account_memories DROP COLUMN account_name_sample;
            END IF;
            
            -- Drop account_code_sample if exists
            IF EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name = 'standardized_account_memories' 
                AND column_name = 'account_code_sample'
            ) THEN
                ALTER TABLE standardized_account_memories DROP COLUMN account_code_sample;
            END IF;
            
            -- Drop normalized_account_name if exists
            IF EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name = 'standardized_account_memories' 
                AND column_name = 'normalized_account_name'
            ) THEN
                ALTER TABLE standardized_account_memories DROP COLUMN normalized_account_name;
            END IF;
            
            -- Drop statement_tab if exists
            IF EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name = 'standardized_account_memories' 
                AND column_name = 'statement_tab'
            ) THEN
                ALTER TABLE standardized_account_memories DROP COLUMN statement_tab;
            END IF;
            
            -- Drop main_tab if exists
            IF EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name = 'standardized_account_memories' 
                AND column_name = 'main_tab'
            ) THEN
                ALTER TABLE standardized_account_memories DROP COLUMN main_tab;
            END IF;
            
            -- Drop sub_tab if exists
            IF EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name = 'standardized_account_memories' 
                AND column_name = 'sub_tab'
            ) THEN
                ALTER TABLE standardized_account_memories DROP COLUMN sub_tab;
            END IF;
            
            -- Drop detail_tab if exists
            IF EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name = 'standardized_account_memories' 
                AND column_name = 'detail_tab'
            ) THEN
                ALTER TABLE standardized_account_memories DROP COLUMN detail_tab;
            END IF;
            
            -- Drop classification_path_id if exists
            IF EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name = 'standardized_account_memories' 
                AND column_name = 'classification_path_id'
            ) THEN
                ALTER TABLE standardized_account_memories DROP COLUMN classification_path_id;
            END IF;
            
            -- Drop is_confirmed if exists
            IF EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name = 'standardized_account_memories' 
                AND column_name = 'is_confirmed'
            ) THEN
                ALTER TABLE standardized_account_memories DROP COLUMN is_confirmed;
            END IF;
            
            -- Drop usage_count if exists
            IF EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name = 'standardized_account_memories' 
                AND column_name = 'usage_count'
            ) THEN
                ALTER TABLE standardized_account_memories DROP COLUMN usage_count;
            END IF;
            
            -- Drop accepted_count if exists
            IF EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name = 'standardized_account_memories' 
                AND column_name = 'accepted_count'
            ) THEN
                ALTER TABLE standardized_account_memories DROP COLUMN accepted_count;
            END IF;
            
            -- Drop corrected_count if exists
            IF EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name = 'standardized_account_memories' 
                AND column_name = 'corrected_count'
            ) THEN
                ALTER TABLE standardized_account_memories DROP COLUMN corrected_count;
            END IF;
            
            -- Drop row_snapshot_json if exists
            IF EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name = 'standardized_account_memories' 
                AND column_name = 'row_snapshot_json'
            ) THEN
                ALTER TABLE standardized_account_memories DROP COLUMN row_snapshot_json;
            END IF;
        END $$;
    """)
    
    # 9. Restore dropped columns to engagement_files table
    op.execute("""
        DO $$ 
            BEGIN
                -- Add updated_by_user_id if not exists
                IF NOT EXISTS (
                    SELECT 1 FROM information_schema.columns 
                    WHERE table_name = 'engagement_files' 
                    AND column_name = 'updated_by_user_id'
                ) THEN
                    ALTER TABLE engagement_files ADD COLUMN updated_by_user_id INTEGER;
                END IF;
                
                -- Add workflow_state if not exists
                IF NOT EXISTS (
                    SELECT 1 FROM information_schema.columns 
                    WHERE table_name = 'engagement_files' 
                    AND column_name = 'workflow_state'
                ) THEN
                    ALTER TABLE engagement_files ADD COLUMN workflow_state VARCHAR(50) NOT NULL DEFAULT 'draft';
                END IF;
            END $$;
    """)

    # 10. Restore dropped columns from clients table
    op.execute("""
        DO $$ 
            BEGIN
                -- Drop unified_number constraint if exists
                IF EXISTS (
                    SELECT 1 FROM information_schema.table_constraints 
                    WHERE table_name = 'clients' 
                    AND constraint_name = 'uq_clients_unified_number'
                    AND constraint_type = 'UNIQUE'
                ) THEN
                    ALTER TABLE clients DROP CONSTRAINT uq_clients_unified_number;
                END IF;
                
                -- Drop unified_number if exists
                IF EXISTS (
                    SELECT 1 FROM information_schema.columns 
                    WHERE table_name = 'clients' 
                    AND column_name = 'unified_number'
                ) THEN
                    ALTER TABLE clients DROP COLUMN unified_number;
                END IF;
                
                -- Drop is_active if exists
                IF EXISTS (
                    SELECT 1 FROM information_schema.columns 
                    WHERE table_name = 'clients' 
                    AND column_name = 'is_active'
                ) THEN
                    ALTER TABLE clients DROP COLUMN is_active;
                END IF;
            END $$;
    """)
    
    # 10. Drop added columns from classification_memories
    op.execute("""
        DO $$ 
            BEGIN
                -- Drop public_code if exists
                IF EXISTS (
                    SELECT 1 FROM information_schema.columns 
                    WHERE table_name = 'classification_memories' 
                    AND column_name = 'public_code'
                ) THEN
                    ALTER TABLE classification_memories DROP COLUMN public_code;
                END IF;
                
                -- Drop normalized_account_name if exists
                IF EXISTS (
                    SELECT 1 FROM information_schema.columns 
                    WHERE table_name = 'classification_memories' 
                    AND column_name = 'normalized_account_name'
                ) THEN
                    ALTER TABLE classification_memories DROP COLUMN normalized_account_name;
                END IF;
                
                -- Drop classification_path_id if exists
                IF EXISTS (
                    SELECT 1 FROM information_schema.columns 
                    WHERE table_name = 'classification_memories' 
                    AND column_name = 'classification_path_id'
                ) THEN
                    ALTER TABLE classification_memories DROP COLUMN classification_path_id;
                END IF;
                
                -- Drop account_name_sample if exists
                IF EXISTS (
                    SELECT 1 FROM information_schema.columns 
                    WHERE table_name = 'classification_memories' 
                    AND column_name = 'account_name_sample'
                ) THEN
                    ALTER TABLE classification_memories DROP COLUMN account_name_sample;
                END IF;
                
                -- Drop main_tab if exists
                IF EXISTS (
                    SELECT 1 FROM information_schema.columns 
                    WHERE table_name = 'classification_memories' 
                    AND column_name = 'main_tab'
                ) THEN
                    ALTER TABLE classification_memories DROP COLUMN main_tab;
                END IF;
                
                -- Drop sub_tab if exists
                IF EXISTS (
                    SELECT 1 FROM information_schema.columns 
                    WHERE table_name = 'classification_memories' 
                    AND column_name = 'sub_tab'
                ) THEN
                    ALTER TABLE classification_memories DROP COLUMN sub_tab;
                END IF;
                
                -- Drop detail_tab if exists
                IF EXISTS (
                    SELECT 1 FROM information_schema.columns 
                    WHERE table_name = 'classification_memories' 
                    AND column_name = 'detail_tab'
                ) THEN
                    ALTER TABLE classification_memories DROP COLUMN detail_tab;
                END IF;
                
                -- Drop client_id if exists
                IF EXISTS (
                    SELECT 1 FROM information_schema.columns 
                    WHERE table_name = 'classification_memories' 
                    AND column_name = 'client_id'
                ) THEN
                    ALTER TABLE classification_memories DROP COLUMN client_id;
                END IF;
                
                -- Drop usage_count if exists
                IF EXISTS (
                    SELECT 1 FROM information_schema.columns 
                    WHERE table_name = 'classification_memories' 
                    AND column_name = 'usage_count'
                ) THEN
                    ALTER TABLE classification_memories DROP COLUMN usage_count;
                END IF;
                
                -- Drop accepted_count if exists
                IF EXISTS (
                    SELECT 1 FROM information_schema.columns 
                    WHERE table_name = 'classification_memories' 
                    AND column_name = 'accepted_count'
                ) THEN
                    ALTER TABLE classification_memories DROP COLUMN accepted_count;
                END IF;
                
                -- Drop corrected_count if exists
                IF EXISTS (
                    SELECT 1 FROM information_schema.columns 
                    WHERE table_name = 'classification_memories' 
                    AND column_name = 'corrected_count'
                ) THEN
                    ALTER TABLE classification_memories DROP COLUMN corrected_count;
                END IF;
            END $$;
    """)
