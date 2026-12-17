
"""migrate embeddings to voyage 256 dimensions

Revision ID: 80f6272a3675
Revises: d3ea060a42f3
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import pgvector.sqlalchemy


revision: str = '80f6272a3675'
down_revision: Union[str, Sequence[str], None] = 'd3ea060a42f3'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:

    # Preserve the existing 384-dimensional embeddings
    op.alter_column(
        'knowledge_chunks',
        'embedding',
        new_column_name='embedding_384',
        existing_type=pgvector.sqlalchemy.vector.VECTOR(dim=384),
        existing_nullable=False,
    )

    # Allow the old column to be NULL for newly inserted records
    op.alter_column(
        'knowledge_chunks',
        'embedding_384',
        existing_type=pgvector.sqlalchemy.vector.VECTOR(dim=384),
        existing_nullable=False,
        nullable=True,
    )

    # Add a new column for Voyage's 256-dimensional embeddings
    op.add_column(
        'knowledge_chunks',
        sa.Column(
            'embedding',
            pgvector.sqlalchemy.vector.VECTOR(dim=256),
            nullable=True,
        )
    )


def downgrade() -> None:

    # Remove the new Voyage embedding column
    op.drop_column('knowledge_chunks', 'embedding')

    # Restore the original column name
    op.alter_column(
        'knowledge_chunks',
        'embedding_384',
        new_column_name='embedding',
        existing_type=pgvector.sqlalchemy.vector.VECTOR(dim=384),
        existing_nullable=True,
        nullable=False,
    )
