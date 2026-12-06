from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, SubmitField
from wtforms.validators import DataRequired, Length, ValidationError

from app.models.oficio import Oficio
from app.models.personagem import Personagem


class OficioForm(FlaskForm):
    nome = StringField(
        'Nome',
        validators=[
            DataRequired(message='Informe o nome do ofício.'),
            Length(max=65, message='O nome deve ter no máximo 65 caracteres.')
        ]
    )

    ferramentas = TextAreaField(
        'Ferramentas',
        validators=[DataRequired(message='Informe as ferramentas do ofício.')]
    )

    descricao = TextAreaField(
        'Descrição',
        validators=[DataRequired(message='Informe a descrição do ofício.')]
    )


    personagens = SelectField(
        'Personagem',
        coerce=int,
        validators=[DataRequired(message='Selecione o personagem.')]
    )
    submit = SubmitField('Salvar')

    def __init__(self, oficio_id=None, *args, **kwargs):
        self.oficio_id = oficio_id
        super().__init__(*args, **kwargs)
        self.personagens.choices = [
            (personagem.id, personagem.nome)
            for personagem in Personagem.query.order_by(Personagem.nome).all()
        ]

    def validate_nome(self, nome):
        existente = Oficio.query.filter(
            Oficio.nome == nome.data.strip(),
            Oficio.id != self.oficio_id
        ).first()
        if existente:
            raise ValidationError('Já existe um ofício com esse nome.')
