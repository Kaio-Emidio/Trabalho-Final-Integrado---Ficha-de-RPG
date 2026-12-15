from flask import render_template, redirect, url_for, flash, Blueprint, request, abort
from flask_login import current_user, login_required
from app import app, db
from app.forms.oficio_form import OficioForm
from app.models.oficio import Oficio
from app.models.usuario import Usuario
from sqlalchemy.exc import SQLAlchemyError

oficio_bp = Blueprint("oficio", __name__)

@oficio_bp.route("/oficios")
def oficios():
    logado = current_user.is_authenticated
    adm = logado and current_user.role == Usuario.ROLES['ADM']

    oficios = Oficio.query.order_by(Oficio.nome).all()

    return render_template('oficio.html',
                           logado=logado,
                           adm=adm,
                           oficios=oficios)


@oficio_bp.route("/oficios/novo", methods=["GET", "POST"])
@login_required
def admin_novo_oficio():
    if current_user.role != Usuario.ROLES['ADM']:
        abort(403)
    formulario = OficioForm()
    if formulario.validate_on_submit():
        oficio = Oficio(
            nome=formulario.nome.data.strip(),
            ferramentas=formulario.ferramentas.data,
            descricao=formulario.descricao.data
        )
        db.session.add(oficio)
        try:
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception("Erro ao cadastrar ofício")
            flash("Não foi possível cadastrar o ofício.", "error")
        else:
            flash("Ofício cadastrado com sucesso.", "success")
            return redirect(url_for('oficio.oficios'))

    return render_template("wiki/forms/oficio_form.html",
                           title="Adicionar ofício",
                           formulario=formulario,
                           acao="Adicionar ofício")


@oficio_bp.route("/admin/oficios/<int:oficio_id>/editar", methods=["GET", "POST"])
@login_required
def admin_editar_oficio(oficio_id):
    if current_user.role != Usuario.ROLES['ADM']:
        abort(403)

    oficio = db.session.get(Oficio, oficio_id)
    if oficio is None:
        abort(404)

    formulario = OficioForm(oficio_id=oficio.id, obj=oficio)
    if formulario.validate_on_submit():
        oficio.nome = formulario.nome.data.strip()
        oficio.ferramentas = formulario.ferramentas.data
        oficio.descricao = formulario.descricao.data
        try:
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception("Erro ao atualizar ofício %s", oficio.id)
            flash("Não foi possível atualizar o ofício.", "error")
        else:
            flash("Ofício atualizado com sucesso.", "success")
            return redirect(url_for('oficio.oficios'))

    return render_template("wiki/forms/oficio_form.html",
                           title="Editar ofício",
                           formulario=formulario,
                           acao="Salvar alterações",
                           oficio=oficio)


@oficio_bp.route("/admin/oficios/<int:oficio_id>/excluir", methods=["POST"])
@login_required
def admin_excluir_oficio(oficio_id):
    if current_user.role != Usuario.ROLES['ADM']:
        abort(403)

    oficio = db.session.get(Oficio, oficio_id)
    if oficio is None:
        abort(404)
    if oficio.personagens:
        flash("Não é possível excluir um ofício vinculado a personagens.",
              "error")
        return redirect(url_for('oficio.oficios'))

    try:
        db.session.delete(oficio)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Erro ao excluir ofício %s", oficio.id)
        flash("Não foi possível excluir o ofício.", "error")
    else:
        flash("Ofício excluído com sucesso.", "success")
    return redirect(url_for('oficio.oficios'))