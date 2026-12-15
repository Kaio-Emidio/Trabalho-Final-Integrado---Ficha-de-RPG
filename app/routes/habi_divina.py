from flask import Blueprint, render_template, redirect, url_for, flash, abort, request
from flask_login import current_user, login_required
from sqlalchemy.exc import SQLAlchemyError

from app import app, db
from app.forms.hab_divina_form import HabDeusForm
from app.models.deus import Deus
from app.models.hab_deus import HabDeus
from app.models.usuario import Usuario

hab_deus_bp = Blueprint("hab_deus", __name__)

@hab_deus_bp.route("/habilidades-deus")
@login_required
def habilidades_deus():
    logado = current_user.is_authenticated
    adm = logado and current_user.role == Usuario.ROLES['ADM']

    habilidades_deus = HabDeus.query.order_by(HabDeus.nome).all()

    return render_template('hab_deus.html',
                           logado=logado,
                           adm=adm,
                           habilidades_deus=habilidades_deus)


@hab_deus_bp.route("/admin/habilidades-deus/novo", methods=["GET", "POST"])
@login_required
def admin_novo_hab_deus():
    if current_user.role != Usuario.ROLES['ADM']:
        abort(403)

    formulario = HabDeusForm()

    if formulario.validate_on_submit():
        deus_nome = formulario.deus.data.strip()
        deus = Deus.query.filter_by(nome=deus_nome).first()
        if deus is None:
            deus = Deus(nome=deus_nome)
            db.session.add(deus)

        hab_deus = HabDeus(
            nome=formulario.nome.data.strip(),
            descricao=formulario.descricao.data,
            nivel=formulario.nivel.data,
            deus=deus,
        )
        db.session.add(hab_deus)
        try:
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception("Erro ao cadastrar habilidade de deus")
            flash("Não foi possível cadastrar a habilidade de deus.", "error")
        else:
            flash("Habilidade de deus cadastrada com sucesso.", "success")
            return redirect(url_for("hab_deus.habilidades_deus"))

    return render_template(
        "wiki/forms/hab_deus_form.html",
        title="Adicionar habilidade de deus",
        formulario=formulario,
        acao="Adicionar habilidade de deus",
    )


@hab_deus_bp.route("/admin/habilidades-deus/<int:hab_deus_id>/editar", methods=["GET", "POST"])
@login_required
def admin_editar_hab_deus(hab_deus_id):
    if current_user.role != Usuario.ROLES['ADM']:
        abort(403)

    hab_deus = db.session.get(HabDeus, hab_deus_id)
    if hab_deus is None:
        abort(404)

    formulario = HabDeusForm(obj=hab_deus)
    if request.method == "GET":
        formulario.deus.data = hab_deus.deus.nome

    if formulario.validate_on_submit():
        deus_nome = formulario.deus.data.strip()
        deus = Deus.query.filter_by(nome=deus_nome).first()
        if deus is None:
            deus = Deus(nome=deus_nome)
            db.session.add(deus)
        hab_deus.deus = deus
        hab_deus.nome = formulario.nome.data.strip()
        hab_deus.nivel = formulario.nivel.data
        hab_deus.descricao = formulario.descricao.data
        try:
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception("Erro ao atualizar habilidade de deus %s", hab_deus.id)
            flash("Não foi possível atualizar a habilidade de deus.", "error")
        else:
            flash("Habilidade de deus atualizada com sucesso.", "success")
            return redirect(url_for('hab_deus.habilidades_deus'))

    return render_template("wiki/forms/hab_deus_form.html",
                           title="Editar habilidade de deus",
                           formulario=formulario,
                           acao="Salvar alterações",
                           hab_deus=hab_deus)


@hab_deus_bp.route("/admin/habilidades-deus/<int:hab_deus_id>/excluir", methods=["POST"])
@login_required
def admin_excluir_hab_deus(hab_deus_id):
    if current_user.role != Usuario.ROLES['ADM']:
        abort(403)

    hab_deus = db.session.get(HabDeus, hab_deus_id)
    if hab_deus is None:
        abort(404)
    if hab_deus.personagens:
        flash("Não é possível excluir uma habilidade de deus vinculada a personagens.",
              "error")
        return redirect(url_for('hab_deus.habilidades_deus'))

    try:
        db.session.delete(hab_deus)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Erro ao excluir habilidade de deus %s", hab_deus.id)
        flash("Não foi possível excluir a habilidade de deus.", "error")
    else:
        flash("Habilidade de deus excluída com sucesso.", "success")
    return redirect(url_for('hab_deus.habilidades_deus'))
