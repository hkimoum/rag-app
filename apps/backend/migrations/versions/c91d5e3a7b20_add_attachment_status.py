"""add attachment status

Revision ID: c91d5e3a7b20
Revises: b7f4c2d8e915
Create Date: 2026-12-30 14:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "c91d5e3a7b20"
down_revision: str | Sequence[str] | None = "b7f4c2d8e915"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "attachment", sa.Column("status", sa.String(length=20), nullable=True)
    )
    # Files without chunks are not searchable; `failed` offers them a retry.
    op.execute(
        """
        UPDATE attachment SET status = CASE
            WHEN EXISTS (
                SELECT 1 FROM document_chunk WHERE source = attachment.storage_key
            ) THEN 'embedded' ELSE 'failed' END
        """
    )
    op.alter_column("attachment", "status", nullable=False)


def downgrade() -> None:
    op.drop_column("attachment", "status")
