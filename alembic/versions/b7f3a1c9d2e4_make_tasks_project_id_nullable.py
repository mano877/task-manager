"""make tasks.project_id nullable

Revision ID: b7f3a1c9d2e4
Revises: 274ce53f5047
Create Date: 2026-08-06 00:00:00.000000
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'b7f3a1c9d2e4'
down_revision: Union[str, None] = '274ce53f5047'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column('tasks', 'project_id', existing_type=sa.Integer(), nullable=True)


def downgrade() -> None:
    op.alter_column('tasks', 'project_id', existing_type=sa.Integer(), nullable=False)
