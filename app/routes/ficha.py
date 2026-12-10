from flask import Blueprint, render_template

ficha_bp = Blueprint("ficha", __name__)

@ficha_bp.route("/ficha/<id>")
@login_required
def ficha_personagem(id):
    logado = current_user.is_authenticated
    modal_perfil = ModalPerfilForm()
    modal_atb = ModalAtributosForm()
    modal_camov = ModalCaMovForm()
    return render_template('ficha.html',
                           logado = logado,
                           nome = 'Rogerinho',
                           modal_perfil = modal_perfil,
                           modal_atb = modal_atb,
                           modal_camov = modal_camov)