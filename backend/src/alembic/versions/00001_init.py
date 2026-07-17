"""init

Revision ID: 00001
Revises:
Create Date: 2026-07-17 00:00:00.000000

"""

import uuid

import sqlalchemy as sa

from alembic import op
from auth.hash import Hash
from settings import get_settings

settings = get_settings()

# revision identifiers, used by Alembic.
revision = "00001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    users_table = op.create_table(
        "user",
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("password", sa.String(), nullable=False),
        sa.Column("is_admin", sa.Boolean(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
    )

    op.bulk_insert(
        users_table,
        [
            {
                "id": uuid.uuid4(),
                "email": settings.admin_email,
                "password": Hash.get_password_hash(settings.admin_password),
                "is_admin": True,
                "is_active": True,
            }
        ],
    )


def downgrade() -> None:
    op.drop_table("user")
