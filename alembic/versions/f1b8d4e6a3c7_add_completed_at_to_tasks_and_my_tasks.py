"""add completed_at to tasks and my_tasks

Revision ID: f1b8d4e6a3c7
Revises: e5a3c9d7f102
Create Date: 2026-08-06 00:00:00.000000
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'f1b8d4e6a3c7'
down_revision: Union[str, None] = 'e5a3c9d7f102'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('tasks', sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True))
    op.add_column('my_tasks', sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True))


def downgrade() -> None:
    op.drop_column('my_tasks', 'completed_at')
    op.drop_column('tasks', 'completed_at')
