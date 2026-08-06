"""convert deadline to timestamptz

Revision ID: 274ce53f5047
Revises: 6e0e818101a9
Create Date: 2026-08-05 14:59:10.764380
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '274ce53f5047'
down_revision: Union[str, None] = '6e0e818101a9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.execute(
        "ALTER TABLE tasks ALTER COLUMN deadline TYPE TIMESTAMPTZ USING deadline AT TIME ZONE 'UTC'"
    )

def downgrade():
    op.execute(
        "ALTER TABLE tasks ALTER COLUMN deadline TYPE TIMESTAMP USING deadline AT TIME ZONE 'UTC'"
    )
