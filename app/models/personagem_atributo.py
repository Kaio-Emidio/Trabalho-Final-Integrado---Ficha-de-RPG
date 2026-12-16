from app import db


class Personagem_Atributo(db.Model):
    __tablename__ = "personagem_atributo"

    id = db.Column(db.Integer, primary_key=True)

    id_personagem = db.Column(
        db.Integer,
        db.ForeignKey("personagem.id"),
        nullable=False,
    )
    id_atributo = db.Column(
        db.Integer,
        db.ForeignKey("atributo.id"),
        nullable=False,
    )

    # Valor original do atributo e bônus adicionais configuráveis.
    valor = db.Column(db.Integer, nullable=False, default=10)
    outro_bonus = db.Column(db.Integer, nullable=False, default=0)

    # Proficiência e bônus adicional específico da salvaguarda.
    proficiencia_salvaguarda = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )
    outro_bonus_salvaguarda = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    personagem = db.relationship(
        "Personagem",
        back_populates="atributos",
    )
    atributo = db.relationship(
        "Atributo",
        back_populates="personagens",
    )
