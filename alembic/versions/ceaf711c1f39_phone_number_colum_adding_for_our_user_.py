"""phone number colum adding for our user table

Revision ID: ceaf711c1f39
Revises: 
Create Date: 2026-12-26 16:13:29.186516

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'ceaf711c1f39'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('users',sa.Column('phone_number',sa.String(20),nullable=True))


def downgrade() -> None:
    pass
    # op.drop_column('users','phone_number') --in terminal --alembic downgrade -1
