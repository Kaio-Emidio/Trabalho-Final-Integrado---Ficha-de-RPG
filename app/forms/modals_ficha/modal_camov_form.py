from flask_wtf import FlaskForm
from wtforms import IntegerField, SubmitField

class ModalCaMovForm(FlaskForm):
    mov_bonus = IntegerField('Bônus de Movimento')
    ca_base = IntegerField('Classe de Armadura base')
    ca_bonus = IntegerField('Bônus de Classe de Armadura')

    submit = SubmitField("Salvar")