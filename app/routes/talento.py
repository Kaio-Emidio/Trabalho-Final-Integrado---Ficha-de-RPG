from flask import render_template, redirect, url_for, flash, Blueprint, request, abort
from flask_login import current_user, login_required
from app import app, db
from app.forms.talento_form import TalentoForm
from app.models.talento import Talento
from app.models.usuario import Usuario
from sqlalchemy.exc import SQLAlchemyError

talento_bp = Blueprint("talento", __name__)


@talento_bp.route("/talentos")
@login_required
def talentos():
    logado = current_user.is_authenticated
    adm = logado and current_user.role == Usuario.ROLES['ADM']

    talentos = Talento.query.order_by(Talento.nome).all()

    return render_template('talento.html',
                           logado=logado,
                           adm=adm,
                           talentos=talentos)


@talento_bp.route("/admin/talentos/novo", methods=["GET", "POST"])
@login_required
def admin_novo_talento():
    if current_user.role != Usuario.ROLES['ADM']:
        abort(403)

    formulario = TalentoForm()
    if formulario.validate_on_submit():
        talento = Talento(
            nome=formulario.nome.data.strip(),
            descricao=formulario.descricao.data
        )
        db.session.add(talento)
        try:
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception("Erro ao cadastrar talento")
            flash("Não foi possível cadastrar o talento.", "error")
        else:
            flash("Talento cadastrado com sucesso.", "success")
            return redirect(url_for('talento.talentos'))

    return render_template("wiki/forms/talento_form.html",
                           title="Adicionar talento",
                           formulario=formulario,
                           acao="Adicionar talento")


@talento_bp.route("/admin/talentos/<int:talento_id>/editar", methods=["GET", "POST"])
@login_required
def admin_editar_talento(talento_id):
    if current_user.role != Usuario.ROLES['ADM']:
        abort(403)

    talento = db.session.get(Talento, talento_id)
    if talento is None:
        abort(404)

    formulario = TalentoForm(talento_id=talento.id, obj=talento)
    if formulario.validate_on_submit():
        talento.nome = formulario.nome.data.strip()
        talento.descricao = formulario.descricao.data
        try:
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception("Erro ao atualizar talento %s", talento.id)
            flash("Não foi possível atualizar o talento.", "error")
        else:
            flash("Talento atualizado com sucesso.", "success")
            return redirect(url_for('talento.talentos'))

    return render_template("wiki/forms/talento_form.html",
                           title="Editar talento",
                           formulario=formulario,
                           acao="Salvar alterações",
                           talento=talento)


@talento_bp.route("/admin/talentos/<int:talento_id>/excluir", methods=["POST"])
@login_required
def admin_excluir_talento(talento_id):
    if current_user.role != Usuario.ROLES['ADM']:
        abort(403)

    talento = db.session.get(Talento, talento_id)
    if talento is None:
        abort(404)
    if talento.personagens:
        flash("Não é possível excluir um talento vinculado a personagens.",
              "error")
        return redirect(url_for('talento.talentos'))

    try:
        db.session.delete(talento)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Erro ao excluir talento %s", talento.id)
        flash("Não foi possível excluir o talento.", "error")
    else:
        flash("Talento excluído com sucesso.", "success")
    return redirect(url_for('talento.talentos'))