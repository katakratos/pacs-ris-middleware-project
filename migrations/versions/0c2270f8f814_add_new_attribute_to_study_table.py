"""Add new attribute to study table

Revision ID: 0c2270f8f814
Revises: 4667091968cf
Create Date: 2025-09-18 21:02:46.870061

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '0c2270f8f814'
down_revision: Union[str, None] = '4667091968cf'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    # Ajoute la colonne en nullable
    op.add_column('study', sa.Column('created_at', sa.DateTime(), nullable=True))
    # Mets à jour les valeurs existantes
    op.execute("UPDATE study SET created_at = CURRENT_TIMESTAMP")
    # (Ne pas rendre NOT NULL sur SQLite, sinon erreur)

def downgrade():
    op.drop_column('study', 'created_at')
