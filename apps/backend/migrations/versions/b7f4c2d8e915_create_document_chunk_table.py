"""create document chunk table

Revision ID: b7f4c2d8e915
Revises: d2e7a9c1b503
Create Date: 2026-12-30 12:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from pgvector.sqlalchemy import Vector

revision: str = "b7f4c2d8e915"
down_revision: str | Sequence[str] | None = "d2e7a9c1b503"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    # Column names are the PGVectorStore defaults, plus `source` to filter on.
    op.create_table(
        "document_chunk",
        sa.Column("langchain_id", sa.Uuid(), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("embedding", Vector(1024), nullable=False),
        sa.Column("source", sa.String(length=1024), nullable=False),
        sa.Column("langchain_metadata", sa.JSON(), nullable=True),
        sa.PrimaryKeyConstraint("langchain_id"),
    )
    op.create_index("ix_document_chunk_source", "document_chunk", ["source"])


def downgrade() -> None:
    op.drop_table("document_chunk")
