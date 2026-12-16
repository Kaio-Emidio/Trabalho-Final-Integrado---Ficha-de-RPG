"""Compatibility bridge for databases recorded at revision bc34de56fa78.

Revision ID: bc34de56fa78
Revises: 87be5b94ff16
"""

from alembic import op
import sqlalchemy as sa


# The missing revision's schema changes are reflected in the tracked database.
revision = "bc34de56fa78"
down_revision = "87be5b94ff16"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("defeito") as batch_op:
        batch_op.alter_column(
            "id_personagem",
            existing_type=sa.INTEGER(),
            nullable=True,
        )

    with op.batch_alter_table("talento") as batch_op:
        batch_op.alter_column(
            "id_personagem",
            existing_type=sa.INTEGER(),
            nullable=True,
        )


def downgrade():
    with op.batch_alter_table("talento") as batch_op:
        batch_op.alter_column(
            "id_personagem",
            existing_type=sa.INTEGER(),
            nullable=False,
        )

    with op.batch_alter_table("defeito") as batch_op:
        batch_op.alter_column(
            "id_personagem",
            existing_type=sa.INTEGER(),
            nullable=False,
        )
