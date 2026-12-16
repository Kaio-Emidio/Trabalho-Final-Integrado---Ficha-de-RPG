from flask import Blueprint, abort, flash, redirect, render_template, url_for
from flask_login import current_user, login_required
from sqlalchemy.exc import SQLAlchemyError

from app import app, db
from app.forms.magia import MagiaForm
from app.models.magia import Magia
from app.models.usuario import Usuario

magia_bp = Blueprint("magia", __name__)


@magia_bp.route("/magias")
@login_required
def magias():
    logado = current_user.is_authenticated
    adm = logado and current_user.role == Usuario.ROLES['ADM']
    magias = Magia.query.order_by(Magia.nome).all()

    return render_template(
        "magia.html",
        logado=logado,
        adm=adm,
        magias=magias,
    )


@magia_bp.route("/admin/magias/novo", methods=["GET", "POST"])
@login_required
def admin_nova_magia():
    if current_user.role != Usuario.ROLES['ADM']:
        abort(403)

    formulario = MagiaForm()
    if formulario.validate_on_submit():
        magia = Magia(
            nome=formulario.nome.data.strip(),
            escola=formulario.escola.data.strip() if formulario.escola.data else None,
            circulo=formulario.circulo.data,
            tempo_de_conjuracao=(
                formulario.tempo_de_conjuracao.data.strip()
                if formulario.tempo_de_conjuracao.data else None
            ),
            alcance=formulario.alcance.data.strip() if formulario.alcance.data else None,
            componentes=(
                formulario.componentes.data.strip()
                if formulario.componentes.data else None
            ),
            duracao=formulario.duracao.data.strip() if formulario.duracao.data else None,
            descricao=formulario.descricao.data or None,
        )
        db.session.add(magia)
        try:
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception("Erro ao cadastrar magia")
            flash("Não foi possível cadastrar a magia.", "error")
        else:
            flash("Magia cadastrada com sucesso.", "success")
            return redirect(url_for("magia.magias"))

    return render_template(
        "wiki/forms/magia_form.html",
        title="Adicionar magia",
        formulario=formulario,
        acao="Adicionar magia",
    )


@magia_bp.route("/admin/magias/<int:magia_id>/editar", methods=["GET", "POST"])
@login_required
def admin_editar_magia(magia_id):
    if current_user.role != Usuario.ROLES['ADM']:
        abort(403)

    magia = db.session.get(Magia, magia_id)
    if magia is None:
        abort(404)

    formulario = MagiaForm(obj=magia)
    if formulario.validate_on_submit():
        formulario.populate_obj(magia)
        magia.nome = magia.nome.strip()
        for campo in (
            "escola",
            "tempo_de_conjuracao",
            "alcance",
            "componentes",
            "duracao",
        ):
            valor = getattr(magia, campo)
            valor = valor.strip() if valor else None
            setattr(magia, campo, valor or None)
        magia.descricao = magia.descricao or None
        try:
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception("Erro ao atualizar magia %s", magia.id)
            flash("Não foi possível atualizar a magia.", "error")
        else:
            flash("Magia atualizada com sucesso.", "success")
            return redirect(url_for("magia.magias"))

    return render_template(
        "wiki/forms/magia_form.html",
        title="Editar magia",
        formulario=formulario,
        acao="Salvar alterações",
        magia=magia,
    )


@magia_bp.route("/admin/magias/<int:magia_id>/excluir", methods=["POST"])
@login_required
def admin_excluir_magia(magia_id):
    if current_user.role != Usuario.ROLES['ADM']:
        abort(403)

    magia = db.session.get(Magia, magia_id)
    if magia is None:
        abort(404)
    if magia.personagens:
        flash("Não é possível excluir uma magia vinculada a personagens.", "error")
        return redirect(url_for("magia.magias"))

    try:
        db.session.delete(magia)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Erro ao excluir magia %s", magia.id)
        flash("Não foi possível excluir a magia.", "error")
    else:
        flash("Magia excluída com sucesso.", "success")
    return redirect(url_for("magia.magias"))