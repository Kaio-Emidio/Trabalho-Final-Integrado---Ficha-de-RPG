from flask import render_template, redirect, url_for, flash, Blueprint, request, abort
from flask_login import current_user, login_required
from app import app, db
from app.forms.hab_raca_form import HabRacaForm
from app.models.hab_raca import HabRaca
from app.models.raca import Raca
from app.models.usuario import Usuario
from sqlalchemy.exc import SQLAlchemyError

hab_raca_bp = Blueprint("hab_raca", __name__)

@hab_raca_bp.route("/wiki/habilidades-raca")
@login_required
def hab_raca():
    adm = current_user.role == Usuario.ROLES['ADM']
    habilidades = (
        HabRaca.query
        .join(Raca)
        .order_by(Raca.nome, HabRaca.raca, HabRaca.nome, HabRaca.descricao)
        .all()
    )

    return render_template(
        "hab_raca.html",
        title="Habilidades de Raça",
        habilidades=habilidades,
        adm=adm
    )


@hab_raca_bp.route("/admin/habilidades-raca/nova", methods=["GET", "POST"])
@login_required
def admin_nova_hab_raca():
    if current_user.role != Usuario.ROLES['ADM']:
        abort(403)

    formulario = HabRacaForm()
    formulario.id_raca.choices = [
        (raca.id, raca.nome)
        for raca in Raca.query.order_by(Raca.nome).all()
    ]

    if formulario.validate_on_submit():
        habilidade = HabRaca(
            id_raca=formulario.id_raca.data,
            nome=formulario.nome.data.strip(),
            descricao=formulario.descricao.data.strip()
        )
        db.session.add(habilidade)
        try:
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception("Erro ao cadastrar habilidade de raça")
            flash("Não foi possível cadastrar a habilidade.", "error")
        else:
            flash("Habilidade cadastrada com sucesso.", "success")
            return redirect(url_for('hab_raca.hab_raca'))

    return render_template(
        "wiki/forms/hab_raca_form.html",
        title="Adicionar habilidade de raça",
        formulario=formulario,
        acao="Adicionar habilidade"
    )


@hab_raca_bp.route("/admin/habilidades-raca/<int:habilidade_id>/editar", methods=["GET", "POST"])
@login_required
def admin_editar_hab_raca(habilidade_id):
    if current_user.role != Usuario.ROLES['ADM']:
        abort(403)

    habilidade = db.session.get(HabRaca, habilidade_id)
    if habilidade is None:
        abort(404)

    formulario = HabRacaForm(obj=habilidade)
    formulario.id_raca.choices = [
        (raca.id, raca.nome)
        for raca in Raca.query.order_by(Raca.nome).all()
    ]

    if request.method == "GET":
        formulario.id_raca.data = habilidade.id_raca

    if formulario.validate_on_submit():
        habilidade.id_raca = formulario.id_raca.data
        habilidade.nome = formulario.nome.data.strip()
        habilidade.descricao = formulario.descricao.data.strip()
        try:
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception("Erro ao atualizar habilidade de raça %s", habilidade.id)
            flash("Não foi possível atualizar a habilidade.", "error")
        else:
            flash("Habilidade atualizada com sucesso.", "success")
            return redirect(url_for('hab_raca.hab_raca'))

    return render_template(
        "wiki/forms/hab_raca_form.html",
        title="Editar habilidade de raça",
        formulario=formulario,
        acao="Salvar alterações",
        habilidade=habilidade
    )


@hab_raca_bp.route("/admin/habilidades-raca/<int:habilidade_id>/excluir", methods=["POST"])
@login_required
def admin_excluir_hab_raca(habilidade_id):
    if current_user.role != Usuario.ROLES['ADM']:
        abort(403)

    habilidade = db.session.get(HabRaca, habilidade_id)
    if habilidade is None:
        abort(404)

    try:
        db.session.delete(habilidade)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Erro ao excluir habilidade de raça %s", habilidade.id)
        flash("Não foi possível excluir a habilidade.", "error")
    else:
        flash("Habilidade excluída com sucesso.", "success")

    return redirect(url_for('hab_raca.hab_raca'))
