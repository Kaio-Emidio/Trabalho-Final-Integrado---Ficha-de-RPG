from app import db

class Classe(db.Model):
    id = db.Column(db.Integer, 
                   primary_key=True)
    nome = db.Column(db.String(65),
                     nullable=False,
                     unique=True)
    vida_inicial = db.Column(db.Integer,
                             nullable=False)
    vida_por_nivel = db.Column(db.Integer,
                               nullable=False)
    dado_de_vida = db.Column(db.String(3),
                             nullable=False)
    conjurador = db.Column(db.Boolean,
                           nullable=False,
                           default=False)

    personagens = db.relationship('Personagem',
                                  back_populates='classe')
    habilidades = db.relationship('HabClasse',
                                  back_populates='classe')