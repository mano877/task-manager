"""add category and tags to my_tasks

Revision ID: e5a3c9d7f102
Revises: d291f6a7c8e5
Create Date: 2026-08-06 00:00:00.000000
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = 'e5a3c9d7f102'
down_revision: Union[str, None] = 'd291f6a7c8e5'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('my_tasks', sa.Column('category', sa.String(length=100), nullable=True))
    op.add_column(
        'my_tasks',
        sa.Column('tags', postgresql.ARRAY(sa.String()), server_default='{}', nullable=False),
    )
    op.create_index('idx_my_tasks_category', 'my_tasks', ['user_id', 'category'])
    op.create_index('idx_my_tasks_tags', 'my_tasks', ['tags'], postgresql_using='gin')


def downgrade() -> None:
    op.drop_index('idx_my_tasks_tags', table_name='my_tasks')
    op.drop_index('idx_my_tasks_category', table_name='my_tasks')
    op.drop_column('my_tasks', 'tags')
    op.drop_column('my_tasks', 'category')
