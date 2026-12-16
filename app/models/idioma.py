from app import db


class Idioma(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(65), nullable=False, unique=True)
