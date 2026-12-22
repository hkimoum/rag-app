"""add message parts

Revision ID: c3e8b51f7a20
Revises: a41c7e9d2b05
Create Date: 2026-12-22 15:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision: str = "c3e8b51f7a20"
down_revision: str | Sequence[str] | None = "a41c7e9d2b05"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "message",
        sa.Column(
            "parts", JSONB(), nullable=False, server_default=sa.text("'[]'::jsonb")
        ),
    )
    # Rows saved before this column only kept their text.
    op.execute(
        "UPDATE message SET parts = jsonb_build_array("
        "jsonb_build_object('type', 'text', 'text', content))"
    )


def downgrade() -> None:
    op.drop_column("message", "parts")
