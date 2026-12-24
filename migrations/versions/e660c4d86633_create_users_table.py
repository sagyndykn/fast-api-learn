"""create users table

Revision ID: e660c4d86633
Revises: 
Create Date: 2026-12-24 00:38:02.840644

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e660c4d86633'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.column("id",sa.Integer,nullable=False),
        sa.column("name",sa.String(100),nullable=False),
        sa.column("age",sa.Integer,nullable=False),
        sa.PrimaryKeyConstraint("id")
    )
    


def downgrade() -> None:
    op.drop_table("users")
    
