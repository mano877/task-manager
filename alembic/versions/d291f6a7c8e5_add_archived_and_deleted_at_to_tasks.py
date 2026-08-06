"""add archived and deleted_at to tasks

Revision ID: d291f6a7c8e5
Revises: c4d8e2f1a6b3
Create Date: 2026-08-06 00:00:00.000000
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'd291f6a7c8e5'
down_revision: Union[str, None] = 'c4d8e2f1a6b3'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('tasks', sa.Column('archived', sa.Boolean(), server_default=sa.false(), nullable=False))
    op.add_column('tasks', sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True))
    op.create_index('idx_tasks_user_archived', 'tasks', ['user_id', 'archived'])
    op.create_index('idx_tasks_user_deleted', 'tasks', ['user_id', 'deleted_at'])


def downgrade() -> None:
    op.drop_index('idx_tasks_user_deleted', table_name='tasks')
    op.drop_index('idx_tasks_user_archived', table_name='tasks')
    op.drop_column('tasks', 'deleted_at')
    op.drop_column('tasks', 'archived')
