from flask_wtf import FlaskForm
from wtforms import (
    FieldList,
    Form,
    FormField,
    HiddenField,
    IntegerField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import DataRequired, Length, NumberRange, Optional


class HabilidadeDivinaForm(Form):
    id = HiddenField()
    nome = StringField(
        'Nome da habilidade',
        validators=[
            Optional(),
            Length(max=65, message='O nome deve ter no máximo 65 caracteres.')
        ]
    )
    nivel = IntegerField(
        'Nível',
        validators=[
            Optional(),
            NumberRange(min=1, message='O nível deve ser maior que zero.')
        ]
    )
    descricao = TextAreaField('Descrição', validators=[Optional()])

    def validate(self, extra_validators=None):
        valido = super().validate(extra_validators)
        vazio = not (
            self.nome.data
            or self.nivel.data is not None
            or self.descricao.data
        )
        if vazio and not self.id.data:
            return valido

        for campo, mensagem in (
            (self.nome, 'Informe o nome da habilidade.'),
            (self.nivel, 'Informe o nível da habilidade.'),
            (self.descricao, 'Informe a descrição da habilidade.'),
        ):
            if campo.data is None or (
                isinstance(campo.data, str) and not campo.data.strip()
            ):
                campo.errors.append(mensagem)
                valido = False
        return valido


class DeusForm(FlaskForm):
    nome = StringField(
        'Nome',
        validators=[
            DataRequired(message='Informe o nome do deus.'),
            Length(max=65, message='O nome deve ter no máximo 65 caracteres.')
        ]
    )
    habilidades = FieldList(FormField(HabilidadeDivinaForm), min_entries=1)

    submit = SubmitField('Salvar')