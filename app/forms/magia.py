from flask_wtf import FlaskForm
from wtforms import IntegerField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, InputRequired, Length, NumberRange


class MagiaForm(FlaskForm):
    nome = StringField(
        'Nome',
        validators=[
            DataRequired(message='Informe o nome da magia.'),
            Length(max=65, message='O nome deve ter no máximo 65 caracteres.')
        ]
    )
    escola = StringField(
        'Escola',
        validators=[Length(max=65, message='A escola deve ter no máximo 65 caracteres.')]
    )
    circulo = IntegerField(
        'Círculo',
        validators=[
            InputRequired(message='Informe o círculo da magia.'),
            NumberRange(min=0, message='O círculo não pode ser negativo.')
        ]
    )
    tempo_de_conjuracao = StringField(
        'Tempo de conjuração',
        validators=[Length(max=65, message='O tempo de conjuração deve ter no máximo 65 caracteres.')]
    )
    alcance = StringField(
        'Alcance',
        validators=[Length(max=65, message='O alcance deve ter no máximo 65 caracteres.')]
    )
    componentes = StringField(
        'Componentes',
        validators=[Length(max=65, message='Os componentes devem ter no máximo 65 caracteres.')]
    )
    duracao = StringField(
        'Duração',
        validators=[Length(max=65, message='A duração deve ter no máximo 65 caracteres.')]
    )
    descricao = TextAreaField('Descrição')
    submit = SubmitField('Salvar')