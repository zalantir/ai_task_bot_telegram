"""index fix

Revision ID: 308aaeb659f5
Revises: d479f4963741
Create Date: 2026-02-12 00:54:10.073662

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '308aaeb659f5'
down_revision: Union[str, Sequence[str], None] = 'd479f4963741'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # No-op migration (kept for history)
    pass


def downgrade() -> None:
    """Downgrade schema."""
    # No-op migration (kept for history)
    pass
