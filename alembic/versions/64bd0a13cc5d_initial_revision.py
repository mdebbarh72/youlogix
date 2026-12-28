"""initial_revision

Revision ID: 64bd0a13cc5d
Revises: 002_unified_user_model
Create Date: 2026-12-25 01:19:00.793173

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '64bd0a13cc5d'
down_revision: Union[str, Sequence[str], None] = '002_unified_user_model'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
