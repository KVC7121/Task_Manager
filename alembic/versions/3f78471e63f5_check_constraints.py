"""check constraints

Revision ID: 3f78471e63f5
Revises: 8c1265eee511
Create Date: 2026-12-24 15:52:14.405821

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '3f78471e63f5'
down_revision: Union[str, Sequence[str], None] = '8c1265eee511'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_check_constraint(
        "check_task_status",
        "tasks",
        "status IN ('pending', 'in_progress', 'completed')"
    )

    op.create_check_constraint(
        "check_task_priority",
        "tasks",
        "priority IN ('low', 'medium', 'high')"
    )


def downgrade() -> None:
    op.drop_constraint("check_task_priority", "tasks", type_="check")
    op.drop_constraint("check_task_status", "tasks", type_="check")
