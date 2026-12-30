"""add note views, unique group names and group_notes table

Revision ID: c3f1a7d20b46
Revises: 85b84694ad0f
Create Date: 2026-12-30 15:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c3f1a7d20b46'
down_revision: Union[str, Sequence[str], None] = '85b84694ad0f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        'notes',
        sa.Column('views', sa.Integer(), server_default='0', nullable=False),
    )
    op.alter_column(
        'groups', 'name',
        existing_type=sa.String(length=100),
        type_=sa.String(length=50),
        existing_nullable=False,
    )
    op.create_index(
        'uq_groups_name_lower', 'groups', [sa.text('lower(name)')], unique=True
    )
    op.create_table(
        'group_notes',
        sa.Column('group_id', sa.Integer(), nullable=False),
        sa.Column('note_id', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(['group_id'], ['groups.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['note_id'], ['notes.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('group_id', 'note_id'),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table('group_notes')
    op.drop_index('uq_groups_name_lower', table_name='groups')
    op.alter_column(
        'groups', 'name',
        existing_type=sa.String(length=50),
        type_=sa.String(length=100),
        existing_nullable=False,
    )
    op.drop_column('notes', 'views')
