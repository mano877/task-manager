"""create my_tasks table

Revision ID: c4d8e2f1a6b3
Revises: b7f3a1c9d2e4
Create Date: 2026-08-06 00:00:00.000000
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'c4d8e2f1a6b3'
down_revision: Union[str, None] = 'b7f3a1c9d2e4'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "my_tasks",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), server_default="", nullable=False),
        sa.Column("status", sa.String(length=20), server_default="todo", nullable=False),
        sa.Column("priority", sa.String(length=10), server_default="medium", nullable=False),
        sa.Column("due_date", sa.DateTime(timezone=True), nullable=True),
        sa.Column("archived", sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.CheckConstraint("status IN ('todo', 'in_progress', 'done')", name="ck_my_tasks_status"),
        sa.CheckConstraint("priority IN ('low', 'medium', 'high')", name="ck_my_tasks_priority"),
    )
    op.create_index("idx_my_tasks_user_id", "my_tasks", ["user_id"])
    op.create_index("idx_my_tasks_user_status", "my_tasks", ["user_id", "status"])
    op.create_index("idx_my_tasks_user_deleted", "my_tasks", ["user_id", "deleted_at"])


def downgrade() -> None:
    op.drop_index("idx_my_tasks_user_deleted", table_name="my_tasks")
    op.drop_index("idx_my_tasks_user_status", table_name="my_tasks")
    op.drop_index("idx_my_tasks_user_id", table_name="my_tasks")
    op.drop_table("my_tasks")
