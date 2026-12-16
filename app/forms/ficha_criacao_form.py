from flask_wtf.file import FileAllowed, FileField, FileRequired
from wtforms import BooleanField, IntegerField, SelectField, StringField
from wtforms.validators import (
    DataRequired,
    InputRequired,
    Length,
    NumberRange,
    Optional,
    ValidationError,
)

from app.forms.modals_ficha.modal_perfil_form import ModalPerfilForm


def _valor_atributo(label):
    return IntegerField(
        label,
        default=10,
        validators=[
            DataRequired(message="Informe o valor do atributo."),
            NumberRange(min=1, max=30, message="Use um valor entre 1 e 30."),
        ],
    )


def _contador(label):
    return IntegerField(
        label,
        validators=[
            InputRequired(message="Informe este valor."),
            NumberRange(min=0, message="Use um valor maior ou igual a 0."),
        ],
    )


class SelecaoObrigatoria:
    def __init__(self, message):
        self.message = message

    def __call__(self, form, field):
        if field.data in (None, 0, "0", ""):
            raise ValidationError(self.message)


class FichaCriacaoForm(ModalPerfilForm):
    """Reaproveita os campos do perfil e acrescenta o resto da ficha.

    Os nomes dos campos de atributo seguem o padrão do ModalAtributosForm
    (valor_for, salv_prof_for, ...), assim a ficha em modo de edição usa os
    mesmos nomes que o modal de edição.
    """

    nivel = IntegerField(
        "Nível",
        default=1,
        validators=[
            Optional(),
            NumberRange(min=1, max=20, message="O nível deve estar entre 1 e 20."),
        ],
    )

    # Vida e mana
    vida_atual = _contador("Vida atual")
    vida_temporaria = _contador("Vida temporária")
    mana_atual = _contador("Mana atual")
    dados_vida = _contador("Dados de vida")

    alcunha = StringField(
        "Alcunha",
        validators=[
            DataRequired(message="Informe a alcunha do personagem."),
            Length(max=65, message="A alcunha não pode ter mais de 65 caracteres."),
        ],
    )

    classe = SelectField(
        "Classe",
        coerce=int,
        choices=[],
        validate_choice=False,
        validators=[SelecaoObrigatoria("Selecione uma classe.")],
    )
    raca = SelectField(
        "Raça",
        coerce=int,
        choices=[],
        validate_choice=False,
        validators=[SelecaoObrigatoria("Selecione uma raça.")],
    )
    deus = SelectField(
        "Deus",
        coerce=int,
        choices=[],
        validate_choice=False,
        validators=[SelecaoObrigatoria("Selecione um deus.")],
    )
    oficio = SelectField(
        "Ofício",
        coerce=int,
        choices=[],
        validate_choice=False,
        validators=[SelecaoObrigatoria("Selecione um ofício.")],
    )
    alinhamento = SelectField(
        "Alinhamento",
        coerce=int,
        choices=[],
        validate_choice=False,
        validators=[SelecaoObrigatoria("Selecione um alinhamento.")],
    )
    foto = FileField(
        "Foto do personagem",
        validators=[
            FileRequired(message="Envie uma foto do personagem."),
            FileAllowed(
                ["jpg", "jpeg", "png", "webp", "gif"],
                message="Envie uma imagem JPG, PNG, WEBP ou GIF.",
            ),
        ],
    )

    # Atributos (valor base) e proficiência em salvaguarda
    valor_for = _valor_atributo("Força")
    valor_des = _valor_atributo("Destreza")
    valor_con = _valor_atributo("Constituição")
    valor_int = _valor_atributo("Inteligência")
    valor_sab = _valor_atributo("Sabedoria")
    valor_car = _valor_atributo("Carisma")

    salv_prof_for = BooleanField("Proficiente")
    salv_prof_des = BooleanField("Proficiente")
    salv_prof_con = BooleanField("Proficiente")
    salv_prof_int = BooleanField("Proficiente")
    salv_prof_sab = BooleanField("Proficiente")
    salv_prof_car = BooleanField("Proficiente")
