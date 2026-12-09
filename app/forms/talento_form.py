from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Length, NumberRange


class TalentoForm(FlaskForm):
    nome = StringField(
        'Nome',
        validators=[
            DataRequired(message='Informe o nome do talento.'),
            Length(max=65, message='O nome deve ter no máximo 65 caracteres.')
        ]
    )
    descricao = TextAreaField(
        'Descrição',
        validators=[DataRequired(message='Informe a descrição do talento.')]
    )
    submit = SubmitField('Salvar')
