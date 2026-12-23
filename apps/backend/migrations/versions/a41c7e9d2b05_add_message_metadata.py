"""add message metadata

Revision ID: a41c7e9d2b05
Revises: 6bc3f2a94d11
Create Date: 2026-12-22 12:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "a41c7e9d2b05"
down_revision: str | Sequence[str] | None = "6bc3f2a94d11"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("message", sa.Column("metadata", sa.JSON(), nullable=True))


def downgrade() -> None:
    op.drop_column("message", "metadata")
