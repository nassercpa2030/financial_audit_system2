"""Remove file_status Column from engagement_files - Workflow State Cleanup

This migration removes the file_status column from engagement_files table as part of 
workflow state cleanup. The file status is now managed through the workflow state 
pattern rather than a direct status column.

Revision ID: 007
Revises: 006
Create Date: 2026-04-11 15:30:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '007'
down_revision: Union[str, None] = '006'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Remove file_status column from engagement_files table
    op.drop_column('engagement_files', 'file_status')


def downgrade() -> None:
    # Add back file_status column
    op.add_column('engagement_files', sa.Column('file_status', sa.String(length=50), nullable=False, server_default='draft'))
