"""restrict user_settings.language

Revision ID: b6c4b7a2b0b3
Revises: d479f4963741
Create Date: 2026-02-13 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "b6c4b7a2b0b3"
down_revision: Union[str, Sequence[str], None] = "175e8167601c"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute("UPDATE user_settings SET language='ru' WHERE language NOT IN ('ru','en')")
    op.create_check_constraint(
        "ck_user_settings_language",
        "user_settings",
        "language IN ('ru','en')",
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint("ck_user_settings_language", "user_settings", type_="check")
