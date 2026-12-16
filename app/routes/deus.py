from flask import Blueprint, render_template, redirect, url_for, flash, abort, request
from flask_login import current_user, login_required
from sqlalchemy.exc import SQLAlchemyError
from app import app, db
from app.forms.deus_form import DeusForm
from app.models.deus import Deus
from app.models.hab_deus import HabDeus
from app.models.usuario import Usuario

deus_bp = Blueprint("deus", __name__)


def _salvar_habilidades(deus, formulario):
    habilidades_existentes = {
        str(habilidade.id): habilidade for habilidade in deus.habilidades
    }

    for entrada in formulario.habilidades:
        habilidade_id = entrada.form.id.data
        if not habilidade_id:
            if not (
                entrada.form.nome.data or
                entrada.form.nivel.data is not None or
                entrada.form.descricao.data
            ):
                continue
            habilidade = HabDeus(deus=deus)
            db.session.add(habilidade)
        else:
            habilidade = habilidades_existentes.get(habilidade_id)
            if habilidade is None:
                abort(400)

        habilidade.nome = entrada.form.nome.data.strip()
        habilidade.nivel = entrada.form.nivel.data
        habilidade.descricao = entrada.form.descricao.data.strip()


def _renderizar_formulario(titulo, formulario, acao, deus=None):
    return render_template(
        "wiki/forms/deus_form.html",
        title=titulo,
        formulario=formulario,
        acao=acao,
        deus=deus,
    )


@deus_bp.route("/deus")
@login_required
def deuses():
    logado = current_user.is_authenticated
    adm = logado and current_user.role == Usuario.ROLES['ADM']

    deuses = Deus.query.order_by(Deus.nome).all()

    return render_template('deus.html',
                           logado=logado,
                           adm=adm,
                           deuses=deuses)


@deus_bp.route("/admin/deus/novo", methods=["GET", "POST"])
@login_required
def admin_novo_deus():
    if current_user.role != Usuario.ROLES['ADM']:
        abort(403)

    formulario = DeusForm()
    if request.method == "POST" and "adicionar_habilidade" in request.form:
        formulario.habilidades.append_entry()
        return _renderizar_formulario(
            "Adicionar deus", formulario, "Adicionar deus"
        )

    if formulario.validate_on_submit():
        deus = Deus(nome=formulario.nome.data.strip())
        db.session.add(deus)
        _salvar_habilidades(deus, formulario)
        try:
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception("Erro ao cadastrar um deus")
            flash("Não foi possível cadastrar o deus.", "error")
        else:
            flash("Deus cadastrado com sucesso.", "success")
            return redirect(url_for("deus.deuses"))

    return _renderizar_formulario(
        "Adicionar deus", formulario, "Adicionar deus"
    )


@deus_bp.route("/admin/deus/<int:deus_id>/editar", methods=["GET", "POST"])
@login_required
def admin_editar_deus(deus_id):
    if current_user.role != Usuario.ROLES['ADM']:
        abort(403)

    deus = db.session.get(Deus, deus_id)
    if deus is None:
        abort(404)

    formulario = DeusForm(obj=deus)
    if request.method == "POST" and "adicionar_habilidade" in request.form:
        formulario.habilidades.append_entry()
        return _renderizar_formulario(
            "Editar deus", formulario, "Salvar alterações", deus
        )

    if formulario.validate_on_submit():
        deus.nome = formulario.nome.data.strip()
        _salvar_habilidades(deus, formulario)
        try:
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception("Erro ao atualizar deus %s", deus.id)
            flash("Não foi possível atualizar o deus.", "error")
        else:
            flash("Deus atualizado com sucesso.", "success")
            return redirect(url_for('deus.deuses'))

    return _renderizar_formulario(
        "Editar deus", formulario, "Salvar alterações", deus
    )


@deus_bp.route("/admin/deus/<int:deus_id>/excluir", methods=["POST"])
@login_required
def admin_excluir_deus(deus_id):
    if current_user.role != Usuario.ROLES['ADM']:
        abort(403)

    deus = db.session.get(Deus, deus_id)
    if deus is None:
        abort(404)
    if deus.personagens or deus.habilidades:
        flash("Não é possível excluir um deus vinculado a personagens ou habilidades.",
              "error")
        return redirect(url_for('deus.deuses'))

    try:
        db.session.delete(deus)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Erro ao excluir deus %s", deus.id)
        flash("Não foi possível excluir o deus.", "error")
    else:
        flash("Deus excluído com sucesso.", "success")
    return redirect(url_for('deus.deuses'))
