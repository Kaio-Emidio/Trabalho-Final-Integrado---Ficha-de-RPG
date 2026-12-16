from flask import render_template, redirect, url_for, flash, Blueprint, request, abort
from flask_login import current_user, login_required
from app import app, db
from app.forms.admin_usuario_form import AdminUsuarioForm
from app.services.UsuarioService import UsuarioService
from app.models.usuario import Usuario
from sqlalchemy.exc import SQLAlchemyError

admin_user_bp = Blueprint("admin_user", __name__)


@admin_user_bp.route("/admin/usuarios/<int:usuario_id>/editar", methods=["GET", "POST"])
@login_required
def admin_editar_usuario(usuario_id):
    if not current_user.is_authenticated or current_user.role != Usuario.ROLES['ADM']:
        abort(403)

    usuario = UsuarioService.buscar_por_id(usuario_id)
    if usuario is None:
        abort(404)

    formulario = AdminUsuarioForm(usuario.id, obj=usuario)
    if formulario.validate_on_submit():
        usuario.username = formulario.username.data.strip()
        usuario.email = formulario.email.data.strip().lower()
        try:
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception("Erro ao atualizar usuário %s", usuario.id)
            flash("Não foi possível atualizar o usuário.", "error")
        else:
            flash("Usuário atualizado com sucesso.", "success")
            return redirect(url_for('wiki'))

    return render_template("admin_editar_usuario.html",
                           title="Editar usuário",
                           formulario=formulario,
                           usuario=usuario)


@admin_user_bp.route("/admin/usuarios/<int:usuario_id>/excluir", methods=["POST"])
@login_required
def admin_excluir_usuario(usuario_id):
    if not current_user.is_authenticated or current_user.role != Usuario.ROLES['ADM']:
        abort(403)

    usuario = UsuarioService.buscar_por_id(usuario_id)
    if usuario is None:
        abort(404)
    if usuario.id == current_user.id:
        flash("Você não pode excluir a própria conta de administrador.", "error")
        return redirect(url_for('wiki'))
    if usuario.personagens:
        flash("Não é possível excluir este usuário enquanto ele tiver personagens vinculados.",
              "error")
        return redirect(url_for('wiki'))

    try:
        sucesso = UsuarioService.remover(usuario)
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Erro ao excluir usuário %s", usuario.id)
        flash("Não foi possível excluir o usuário.", "error")
    else:
        if sucesso:
            flash("Usuário excluído com sucesso.", "success")
        else:
            flash("Não foi possível excluir o usuário.", "error")
    return redirect(url_for('wiki'))


@admin_user_bp.route("/admin/usuarios/<int:usuario_id>/promover", methods=["POST"])
@login_required
def admin_promover_usuario(usuario_id):
    if not current_user.is_authenticated or current_user.role != Usuario.ROLES['ADM']:
        abort(403)

    usuario = UsuarioService.buscar_por_id(usuario_id)
    if usuario is None:
        abort(404)
    if usuario.role != Usuario.ROLES['USER']:
        flash("Este usuário não possui perfil padrão.", "error")
        return redirect(url_for('wiki'))

    usuario.role = Usuario.ROLES['ADM']
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Erro ao promover usuário %s", usuario.id)
        flash("Não foi possível promover o usuário.", "error")
    else:
        flash("Usuário promovido a administrador com sucesso.", "success")
    return redirect(url_for('wiki'))


@admin_user_bp.route("/admin/usuarios/<int:usuario_id>/rebaixar", methods=["POST"])
@login_required
def admin_rebaixar_usuario(usuario_id):
    if not current_user.is_authenticated or current_user.role != Usuario.ROLES['ADM']:
        abort(403)

    usuario = UsuarioService.buscar_por_id(usuario_id)
    if usuario is None:
        abort(404)
    if usuario.id == current_user.id:
        flash("Você não pode remover a própria autorização de administrador.", "error")
        return redirect(url_for('wiki'))
    if usuario.role != Usuario.ROLES['ADM']:
        flash("Este usuário não possui perfil de administrador.", "error")
        return redirect(url_for('wiki'))
    if Usuario.query.filter_by(role=Usuario.ROLES['ADM']).count() <= 1:
        flash("Não é possível rebaixar o último administrador.", "error")
        return redirect(url_for('wiki'))

    usuario.role = Usuario.ROLES['USER']
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Erro ao rebaixar usuário %s", usuario.id)
        flash("Não foi possível remover a autorização de administrador.", "error")
    else:
        flash("Administrador rebaixado a usuário padrão com sucesso.", "success")
    return redirect(url_for('wiki'))

