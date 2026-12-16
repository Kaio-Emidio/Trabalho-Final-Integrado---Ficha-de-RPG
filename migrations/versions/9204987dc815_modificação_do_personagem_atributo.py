"""modificação do personagem_atributo

Revision ID: 9204987dc815
Revises: 87be5b94ff16
Create Date: 2026-12-16 08:12:40.663400

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '9204987dc815'
down_revision = 'bc34de56fa78'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('personagem_atributo',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('id_personagem', sa.Integer(), nullable=False),
    sa.Column('id_atributo', sa.Integer(), nullable=False),
    sa.Column('valor', sa.Integer(), nullable=False),
    sa.Column('outro_bonus', sa.Integer(), nullable=False),
    sa.Column('proficiencia_salvaguarda', sa.Boolean(), nullable=False),
    sa.Column('outro_bonus_salvaguarda', sa.Integer(), nullable=False),
    sa.ForeignKeyConstraint(['id_atributo'], ['atributo.id'], ),
    sa.ForeignKeyConstraint(['id_personagem'], ['personagem.id'], ),
    sa.PrimaryKeyConstraint('id')
    )

    op.execute(sa.text("""
        INSERT INTO personagem_atributo (
            id, id_personagem, id_atributo, valor,
            outro_bonus, proficiencia_salvaguarda, outro_bonus_salvaguarda
        )
        SELECT
            id, id_personagem, id_atributo, valor,
            0, proficiencia_salvaguarda, 0
        FROM personagem__atributo
    """))
    op.drop_table('personagem__atributo')


def downgrade():
    op.create_table('personagem__atributo',
    sa.Column('id', sa.INTEGER(), autoincrement=True, nullable=False),
    sa.Column('id_personagem', sa.INTEGER(), autoincrement=False, nullable=False),
    sa.Column('id_atributo', sa.INTEGER(), autoincrement=False, nullable=False),
    sa.Column('valor', sa.INTEGER(), autoincrement=False, nullable=False),
    sa.Column('proficiencia_salvaguarda', sa.BOOLEAN(), autoincrement=False, nullable=False),
    sa.ForeignKeyConstraint(['id_atributo'], ['atributo.id'], name=op.f('personagem__atributo_id_atributo_fkey')),
    sa.ForeignKeyConstraint(['id_personagem'], ['personagem.id'], name=op.f('personagem__atributo_id_personagem_fkey')),
    sa.PrimaryKeyConstraint('id', name=op.f('personagem__atributo_pkey'))
    )

    op.execute(sa.text("""
        INSERT INTO personagem__atributo (
            id, id_personagem, id_atributo, valor, proficiencia_salvaguarda
        )
        SELECT
            id, id_personagem, id_atributo, valor, proficiencia_salvaguarda
        FROM personagem_atributo
    """))
    op.drop_table('personagem_atributo')
