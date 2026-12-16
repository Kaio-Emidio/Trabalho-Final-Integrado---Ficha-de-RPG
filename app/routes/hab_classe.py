from flask import render_template, redirect, url_for, flash, Blueprint, request, abort
from flask_login import current_user, login_required
from app import app, db
from app.forms.hab_classe_form import HabClasseForm
from app.models.hab_classe import HabClasse
from app.models.classe import Classe
from app.models.usuario import Usuario
from sqlalchemy.exc import SQLAlchemyError

hab_classe_bp = Blueprint("hab_classe", __name__)

@hab_classe_bp.route("/wiki/habilidades-classe")
@login_required
def hab_classe():
    adm = current_user.role == Usuario.ROLES['ADM']
    habilidades = (
        HabClasse.query
        .join(Classe)
        .order_by(Classe.nome, HabClasse.nivel, HabClasse.nome)
        .all()
    )

    return render_template(
        "hab_classe.html",
        title="Habilidades de Classe",
        habilidades=habilidades,
        adm=adm
    )


@hab_classe_bp.route("/admin/habilidades-classe/nova", methods=["GET", "POST"])
@login_required
def admin_nova_hab_classe():
    if current_user.role != Usuario.ROLES['ADM']:
        abort(403)

    formulario = HabClasseForm()
    formulario.id_classe.choices = [
        (classe.id, classe.nome)
        for classe in Classe.query.order_by(Classe.nome).all()
    ]

    if formulario.validate_on_submit():
        habilidade = HabClasse(
            id_classe=formulario.id_classe.data,
            nome=formulario.nome.data.strip(),
            nivel=formulario.nivel.data,
            descricao=formulario.descricao.data.strip()
        )
        db.session.add(habilidade)
        try:
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception("Erro ao cadastrar habilidade de classe")
            flash("Não foi possível cadastrar a habilidade.", "error")
        else:
            flash("Habilidade cadastrada com sucesso.", "success")
            return redirect(url_for('hab_classe.hab_classe'))

    return render_template(
        "wiki/forms/hab_classe_form.html",
        title="Adicionar habilidade de classe",
        formulario=formulario,
        acao="Adicionar habilidade"
    )


@hab_classe_bp.route("/admin/habilidades-classe/<int:habilidade_id>/editar", methods=["GET", "POST"])
@login_required
def admin_editar_hab_classe(habilidade_id):
    if current_user.role != Usuario.ROLES['ADM']:
        abort(403)

    habilidade = db.session.get(HabClasse, habilidade_id)
    if habilidade is None:
        abort(404)

    formulario = HabClasseForm(obj=habilidade)
    formulario.id_classe.choices = [
        (classe.id, classe.nome)
        for classe in Classe.query.order_by(Classe.nome).all()
    ]

    if request.method == "GET":
        formulario.id_classe.data = habilidade.id_classe

    if formulario.validate_on_submit():
        habilidade.id_classe = formulario.id_classe.data
        habilidade.nome = formulario.nome.data.strip()
        habilidade.nivel = formulario.nivel.data
        habilidade.descricao = formulario.descricao.data.strip()
        try:
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception("Erro ao atualizar habilidade de classe %s", habilidade.id)
            flash("Não foi possível atualizar a habilidade.", "error")
        else:
            flash("Habilidade atualizada com sucesso.", "success")
            return redirect(url_for('hab_classe.hab_classe'))

    return render_template(
        "wiki/forms/hab_classe_form.html",
        title="Editar habilidade de classe",
        formulario=formulario,
        acao="Salvar alterações",
        habilidade=habilidade
    )


@hab_classe_bp.route("/admin/habilidades-classe/<int:habilidade_id>/excluir", methods=["POST"])
@login_required
def admin_excluir_hab_classe(habilidade_id):
    if current_user.role != Usuario.ROLES['ADM']:
        abort(403)

    habilidade = db.session.get(HabClasse, habilidade_id)
    if habilidade is None:
        abort(404)

    try:
        db.session.delete(habilidade)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Erro ao excluir habilidade de classe %s", habilidade.id)
        flash("Não foi possível excluir a habilidade.", "error")
    else:
        flash("Habilidade excluída com sucesso.", "success")

    return redirect(url_for('hab_classe.hab_classe'))