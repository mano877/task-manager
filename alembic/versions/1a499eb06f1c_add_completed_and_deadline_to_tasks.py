"""add completed and deadline to tasks

Revision ID: 1a499eb06f1c
Revises: 001
Create Date: 2026-07-04 11:59:22.057353
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '1a499eb06f1c'
down_revision: Union[str, None] = '001'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    op.add_column('tasks', sa.Column('completed', sa.Boolean(), nullable=True, server_default='false'))
    op.add_column('tasks', sa.Column('deadline', sa.DateTime(), nullable=True))


def downgrade() -> None:
    op.drop_column('tasks', 'deadline')
    op.drop_column('tasks', 'completed')
