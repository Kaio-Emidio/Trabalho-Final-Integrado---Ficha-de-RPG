from flask import render_template, redirect, url_for, flash, Blueprint, request, abort
from flask_login import current_user, login_required
from app import app, db
from app.forms.defeito_form import DefeitoForm
from app.models.defeito import Defeito
from app.models.usuario import Usuario
from sqlalchemy.exc import SQLAlchemyError

defeito_bp = Blueprint("defeito", __name__)

@defeito_bp.route("/defeitos")
def defeitos():
    logado = current_user.is_authenticated
    adm = logado and current_user.role == Usuario.ROLES['ADM']

    defeitos = Defeito.query.order_by(Defeito.nome).all()

    return render_template('defeito.html',
                           logado=logado,
                           adm=adm,
                           defeitos=defeitos)


@defeito_bp.route("/defeitos/novo", methods=["GET", "POST"])
@login_required
def admin_novo_defeito():
    if current_user.role != Usuario.ROLES['ADM']:
        abort(403)

    formulario = DefeitoForm()
    if formulario.validate_on_submit():
        defeito = Defeito(
            nome=formulario.nome.data.strip(),
            descricao=formulario.descricao.data
        )
        db.session.add(defeito)
        try:
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception("Erro ao cadastrar defeito")
            flash("Não foi possível cadastrar o defeito.", "error")
        else:
            flash("Defeito cadastrado com sucesso.", "success")
            return redirect(url_for('defeito.defeitos'))

    return render_template("wiki/forms/defeito_form.html",
                           title="Adicionar defeito",
                           formulario=formulario,
                           acao="Adicionar defeito")


@defeito_bp.route("/admin/defeitos/<int:defeito_id>/editar", methods=["GET", "POST"])
@login_required
def admin_editar_defeito(defeito_id):
    if current_user.role != Usuario.ROLES['ADM']:
        abort(403)

    defeito = db.session.get(Defeito, defeito_id)
    if defeito is None:
        abort(404)

    formulario = DefeitoForm(defeito_id=defeito.id, obj=defeito)

    if formulario.validate_on_submit():
        defeito.nome = formulario.nome.data.strip()
        defeito.descricao = formulario.descricao.data
        try:
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception("Erro ao atualizar defeito %s", defeito.id)
            flash("Não foi possível atualizar a defeito.", "error")
        else:
            flash("Defeito atualizado com sucesso.", "success")
            return redirect(url_for('defeito.defeitos'))

    return render_template("wiki/forms/defeito_form.html",
                           title="Editar defeito",
                           formulario=formulario,
                           acao="Salvar alterações",
                           defeito=defeito)


@defeito_bp.route("/admin/defeitos/<int:defeito_id>/excluir", methods=["POST"])
@login_required
def admin_excluir_defeito(defeito_id):
    if current_user.role != Usuario.ROLES['ADM']:
        abort(403)

    defeito = db.session.get(Defeito, defeito_id)
    if defeito is None:
        abort(404)
    if defeito.personagens:
        flash("Não é possível excluir um defeito vinculado a personagens.",
              "error")
        return redirect(url_for('defeito.defeitos'))

    try:
        db.session.delete(defeito)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Erro ao excluir defeito %s", defeito.id)
        flash("Não foi possível excluir o defeito.", "error")
    else:
        flash("Defeito excluído com sucesso.", "success")
    return redirect(url_for('defeito.defeitos'))
