from flask import Blueprint, render_template
from flask_login import current_user, login_required

from app.forms.modals_ficha.modal_atributos_form import ModalAtributosForm
from app.forms.modals_ficha.modal_camov_form import ModalCaMovForm
from app.forms.modals_ficha.modal_perfil_form import ModalPerfilForm
from app.forms.modals_ficha.modal_pericias_form import ModalPericiasForm

ficha_bp = Blueprint("ficha", __name__)

@ficha_bp.route("/ficha/<id>")
@login_required
def ficha_personagem(id):
    logado = current_user.is_authenticated
    modal_perfil = ModalPerfilForm()
    modal_atb = ModalAtributosForm()
    modal_camov = ModalCaMovForm()
    modal_pericias = ModalPericiasForm()
    return render_template('ficha.html',
                           logado = logado,
                           nome = 'Rogerinho',
                           modal_perfil = modal_perfil,
                           modal_atb = modal_atb,
                           modal_camov = modal_camov,
                           modal_pericias = modal_pericias)