"""add message feedback

Revision ID: e2b7d4a9c610
Revises: c3e8b51f7a20
Create Date: 2026-12-23 10:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "e2b7d4a9c610"
down_revision: str | Sequence[str] | None = "c3e8b51f7a20"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "message",
        sa.Column(
            "feedback",
            sa.Enum(
                "neutral",
                "positive",
                "negative",
                name="message_feedback",
                native_enum=False,
                create_constraint=True,
            ),
            nullable=False,
            server_default="neutral",
        ),
    )


def downgrade() -> None:
    # Postgres drops the CHECK constraint together with the column.
    op.drop_column("message", "feedback")
