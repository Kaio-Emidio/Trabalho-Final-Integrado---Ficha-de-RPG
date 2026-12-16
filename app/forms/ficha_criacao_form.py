from wtforms import BooleanField, IntegerField
from wtforms.validators import NumberRange, Optional

from app.forms.modals_ficha.modal_perfil_form import ModalPerfilForm


def _valor_atributo():
    return IntegerField(
        "Valor",
        default=10,
        validators=[
            Optional(),
            NumberRange(min=1, max=30, message="Use um valor entre 1 e 30."),
        ],
    )


def _contador():
    return IntegerField(
        "Valor",
        validators=[
            Optional(),
            NumberRange(min=0, message="Use um valor maior ou igual a 0."),
        ],
    )


class FichaCriacaoForm(ModalPerfilForm):
    """Reaproveita os campos do perfil e acrescenta o resto da ficha.

    Os nomes dos campos de atributo seguem o padrão do ModalAtributosForm
    (valor_for, salv_prof_for, ...), assim a ficha em modo de edição usa os
    mesmos nomes que o modal de edição.
    """

    # Vida e mana
    vida_atual = _contador()
    vida_temporaria = _contador()
    mana_atual = _contador()
    dados_vida = _contador()

    # Atributos (valor base) e proficiência em salvaguarda
    valor_for = _valor_atributo()
    valor_des = _valor_atributo()
    valor_con = _valor_atributo()
    valor_int = _valor_atributo()
    valor_sab = _valor_atributo()
    valor_car = _valor_atributo()

    salv_prof_for = BooleanField("Proficiente")
    salv_prof_des = BooleanField("Proficiente")
    salv_prof_con = BooleanField("Proficiente")
    salv_prof_int = BooleanField("Proficiente")
    salv_prof_sab = BooleanField("Proficiente")
    salv_prof_car = BooleanField("Proficiente")
