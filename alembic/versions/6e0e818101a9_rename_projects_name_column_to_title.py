"""rename projects name column to title

Revision ID: 6e0e818101a9
Revises: 1a499eb06f1c
Create Date: 2026-07-06 17:48:49.767339
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '6e0e818101a9'
down_revision: Union[str, None] = '1a499eb06f1c'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    conn = op.get_bind()
    result = conn.execute(sa.text(
        "SELECT column_name FROM information_schema.columns "
        "WHERE table_name = 'projects' AND column_name = 'name'"
    ))
    if result.fetchone():
        op.alter_column('projects', 'name', new_column_name='title')


def downgrade() -> None:
    op.alter_column('projects', 'title', new_column_name='name')
