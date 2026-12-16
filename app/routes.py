from app import app, db
from flask import render_template, redirect, flash, request, url_for, abort
from flask_login import current_user, login_required
#forms
from app.forms.login_form import LoginForm
from app.forms.cadastro_form import CadastroForm
from app.forms.modals_ficha.modal_perfil_form import ModalPerfilForm
from app.forms.modals_ficha.modal_atributos_form import ModalAtributosForm
from app.forms.modals_ficha.modal_camov_form import ModalCaMovForm
from app.forms.admin_usuario_form import AdminUsuarioForm
from app.forms.raca_form import RacaForm
from app.forms.classe_form import ClasseForm
from app.forms.defeito_form import DefeitoForm
from app.forms.hab_classe_form import HabClasseForm
from app.forms.hab_raca_form import HabRacaForm
from app.forms.talento_form import TalentoForm
from app.forms.hab_divina_form import HabDeusForm
from app.forms.oficio_form import OficioForm
from app.services.UsuarioService import UsuarioService
from app.services.AuthenticationService import AuthenticationService
#models
from app.models.usuario import Usuario
from app.models.personagem import Personagem
from app.models.raca import Raca
from app.models.classe import Classe
from app.models.defeito import Defeito
from app.models.hab_classe import HabClasse
from app.models.hab_raca import HabRaca
from app.models.talento import Talento
from app.models.hab_deus import HabDeus
from app.models.oficio import Oficio
from app.models.deus import Deus
from sqlalchemy.exc import SQLAlchemyError

@app.route("/")
def home():
    logado = current_user.is_authenticated
    adm = logado and current_user.role == Usuario.ROLES['ADM']
    personagens = []
    if logado:
        personagens = (Personagem.query
                       .filter_by(id_usuario=current_user.id)
                       .order_by(Personagem.id.desc())
                       .all())
    return render_template('index.html',
                           logado = logado,
                           adm=adm,
                           personagens=personagens)

@app.route("/racas")
def racas():
    logado = current_user.is_authenticated
    adm = logado and current_user.role == Usuario.ROLES['ADM']
    racas = Raca.query.order_by(Raca.nome).all()
    return render_template('racas.html',
                           logado = logado,
                           adm=adm,
                           racas=racas)


@app.route("/classes")
def classes():
    logado = current_user.is_authenticated
    adm = logado and current_user.role == Usuario.ROLES['ADM']

    classes = Classe.query.order_by(Classe.nome).all()

    return render_template('classe.html',
                           logado=logado,
                           adm=adm,
                           classes=classes)


@app.route("/classes/nova", methods=["GET", "POST"])
def admin_nova_classe():
    formulario = ClasseForm()
    if formulario.validate_on_submit():
        classe = Classe(
            nome=formulario.nome.data.strip(),
            vida_inicial=formulario.vida_inicial.data,
            vida_por_nivel=formulario.vida_por_nivel.data,
            dado_de_vida=formulario.dado_de_vida.data.strip()
        )
        db.session.add(classe)
        try:
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception("Erro ao cadastrar classe")
            flash("Não foi possível cadastrar a classe.", "error")
        else:
            flash("Classe cadastrada com sucesso.", "success")
            return redirect(url_for('classes'))

    return render_template("wiki/classe_form.html",
                           title="Adicionar classe",
                           formulario=formulario,
                           acao="Adicionar classe")


@app.route("/admin/classes/<int:classe_id>/editar", methods=["GET", "POST"])
@login_required
def admin_editar_classe(classe_id):
    if current_user.role != Usuario.ROLES['ADM']:
        abort(403)

    classe = db.session.get(Classe, classe_id)
    if classe is None:
        abort(404)

    formulario = ClasseForm(classe_id=classe.id, obj=classe)
    if formulario.validate_on_submit():
        classe.nome = formulario.nome.data.strip()
        classe.vida_inicial = formulario.vida_inicial.data
        classe.vida_por_nivel = formulario.vida_por_nivel.data
        classe.dado_de_vida = formulario.dado_de_vida.data.strip()
        try:
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception("Erro ao atualizar classe %s", classe.id)
            flash("Não foi possível atualizar a classe.", "error")
        else:
            flash("Classe atualizada com sucesso.", "success")
            return redirect(url_for('classes'))

    return render_template("wiki/classe_form.html",
                           title="Editar classe",
                           formulario=formulario,
                           acao="Salvar alterações",
                           classe=classe)


@app.route("/admin/classes/<int:classe_id>/excluir", methods=["POST"])
@login_required
def admin_excluir_classe(classe_id):
    if current_user.role != Usuario.ROLES['ADM']:
        abort(403)

    classe = db.session.get(Classe, classe_id)
    if classe is None:
        abort(404)
    if classe.personagens or classe.habilidades:
        flash("Não é possível excluir uma classe vinculada a personagens ou habilidades.",
              "error")
        return redirect(url_for('classes'))

    try:
        db.session.delete(classe)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Erro ao excluir classe %s", classe.id)
        flash("Não foi possível excluir a classe.", "error")
    else:
        flash("Classe excluída com sucesso.", "success")
    return redirect(url_for('classes'))

@app.route("/wiki/habilidades-classe")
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


@app.route("/admin/habilidades-classe/nova", methods=["GET", "POST"])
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
            return redirect(url_for('hab_classe'))

    return render_template(
        "wiki/hab_classe_form.html",
        title="Adicionar habilidade de classe",
        formulario=formulario,
        acao="Adicionar habilidade"
    )


@app.route("/admin/habilidades-classe/<int:habilidade_id>/editar", methods=["GET", "POST"])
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
            return redirect(url_for('hab_classe'))

    return render_template(
        "wiki/hab_classe_form.html",
        title="Editar habilidade de classe",
        formulario=formulario,
        acao="Salvar alterações",
        habilidade=habilidade
    )


@app.route("/admin/habilidades-classe/<int:habilidade_id>/excluir", methods=["POST"])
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

    return redirect(url_for('hab_classe'))


@app.route("/admin/racas/nova", methods=["GET", "POST"])
@login_required
def admin_nova_raca():
    if current_user.role != Usuario.ROLES['ADM']:
        abort(403)

    formulario = RacaForm()
    if formulario.validate_on_submit():
        raca = Raca(
            nome=formulario.nome.data.strip(),
            tipo_criatura=formulario.tipo_criatura.data.strip(),
            tamanho=formulario.tamanho.data.strip()
        )
        db.session.add(raca)
        try:
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception("Erro ao cadastrar raça")
            flash("Não foi possível cadastrar a raça.", "error")
        else:
            flash("Raça cadastrada com sucesso.", "success")
            return redirect(url_for('racas'))

    return render_template("wiki/raca_form.html",
                           title="Adicionar raça",
                           formulario=formulario,
                           acao="Adicionar raça")


@app.route("/admin/racas/<int:raca_id>/editar", methods=["GET", "POST"])
@login_required
def admin_editar_raca(raca_id):
    if current_user.role != Usuario.ROLES['ADM']:
        abort(403)

    raca = db.session.get(Raca, raca_id)
    if raca is None:
        abort(404)

    formulario = RacaForm(raca_id=raca.id, obj=raca)
    if formulario.validate_on_submit():
        raca.nome = formulario.nome.data.strip()
        raca.tipo_criatura = formulario.tipo_criatura.data.strip()
        raca.tamanho = formulario.tamanho.data.strip()
        try:
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception("Erro ao atualizar raça %s", raca.id)
            flash("Não foi possível atualizar a raça.", "error")
        else:
            flash("Raça atualizada com sucesso.", "success")
            return redirect(url_for('racas'))

    return render_template("wiki/raca_form.html",
                           title="Editar raça",
                           formulario=formulario,
                           acao="Salvar alterações",
                           raca=raca)


@app.route("/admin/racas/<int:raca_id>/excluir", methods=["POST"])
@login_required
def admin_excluir_raca(raca_id):
    if current_user.role != Usuario.ROLES['ADM']:
        abort(403)

    raca = db.session.get(Raca, raca_id)
    if raca is None:
        abort(404)
    if raca.personagens or raca.habilidades:
        flash("Não é possível excluir uma raça vinculada a personagens ou habilidades.",
              "error")
        return redirect(url_for('racas'))

    try:
        db.session.delete(raca)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Erro ao excluir raça %s", raca.id)
        flash("Não foi possível excluir a raça.", "error")
    else:
        flash("Raça excluída com sucesso.", "success")
    return redirect(url_for('racas'))


@app.route("/defeitos")
def defeitos():
    logado = current_user.is_authenticated
    adm = logado and current_user.role == Usuario.ROLES['ADM']

    defeitos = Defeito.query.order_by(Defeito.nome).all()

    return render_template('defeito.html',
                           logado=logado,
                           adm=adm,
                           defeitos=defeitos)


@app.route("/defeitos/novo", methods=["GET", "POST"])
def admin_novo_defeito():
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
            return redirect(url_for('defeitos'))

    return render_template("wiki/defeito_form.html",
                           title="Adicionar defeito",
                           formulario=formulario,
                           acao="Adicionar defeito")


@app.route("/admin/defeitos/<int:defeito_id>/editar", methods=["GET", "POST"])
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
            return redirect(url_for('defeitos'))

    return render_template("wiki/defeito_form.html",
                           title="Editar defeito",
                           formulario=formulario,
                           acao="Salvar alterações",
                           defeito=defeito)


@app.route("/admin/defeitos/<int:defeito_id>/excluir", methods=["POST"])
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
        return redirect(url_for('defeitos'))

    try:
        db.session.delete(defeito)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Erro ao excluir defeito %s", defeito.id)
        flash("Não foi possível excluir o defeito.", "error")
    else:
        flash("Defeito excluído com sucesso.", "success")
    return redirect(url_for('defeitos'))

@app.route("/talentos")
@login_required
def talentos():
    logado = current_user.is_authenticated
    adm = logado and current_user.role == Usuario.ROLES['ADM']

    talentos = Talento.query.order_by(Talento.nome).all()

    return render_template('talento.html',
                           logado=logado,
                           adm=adm,
                           talentos=talentos)

@app.route("/admin/talentos/novo", methods=["GET", "POST"])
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
            return redirect(url_for('talentos'))

    return render_template("wiki/talento_form.html",
                           title="Adicionar talento",
                           formulario=formulario,
                           acao="Adicionar talento")


@app.route("/admin/talentos/<int:talento_id>/editar", methods=["GET", "POST"])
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
            return redirect(url_for('talentos'))

    return render_template("wiki/talento_form.html",
                           title="Editar talento",
                           formulario=formulario,
                           acao="Salvar alterações",
                           talento=talento)


@app.route("/admin/talentos/<int:talento_id>/excluir", methods=["POST"])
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
        return redirect(url_for('talentos'))

    try:
        db.session.delete(talento)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Erro ao excluir talento %s", talento.id)
        flash("Não foi possível excluir o talento.", "error")
    else:
        flash("Talento excluído com sucesso.", "success")
    return redirect(url_for('talentos'))

@app.route("/habilidades-deus")
@login_required
def habilidades_deus():
    logado = current_user.is_authenticated
    adm = logado and current_user.role == Usuario.ROLES['ADM']

    habilidades_deus = HabDeus.query.order_by(HabDeus.nome).all()

    return render_template('hab_deus.html',
                           logado=logado,
                           adm=adm,
                           habilidades_deus=habilidades_deus)

@app.route("/admin/habilidades-deus/novo", methods=["GET", "POST"])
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
            return redirect(url_for("habilidades_deus"))

    return render_template(
        "wiki/hab_deus_form.html",
        title="Adicionar habilidade de deus",
        formulario=formulario,
        acao="Adicionar habilidade de deus",
    )

@app.route("/admin/habilidades-deus/<int:hab_deus_id>/editar", methods=["GET", "POST"])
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
            return redirect(url_for('habilidades_deus'))

    return render_template("wiki/hab_deus_form.html",
                           title="Editar habilidade de deus",
                           formulario=formulario,
                           acao="Salvar alterações",
                           hab_deus=hab_deus)


@app.route("/admin/habilidades-deus/<int:hab_deus_id>/excluir", methods=["POST"])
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
        return redirect(url_for('habilidades_deus'))

    try:
        db.session.delete(hab_deus)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Erro ao excluir habilidade de deus %s", hab_deus.id)
        flash("Não foi possível excluir a habilidade de deus.", "error")
    else:
        flash("Habilidade de deus excluída com sucesso.", "success")
    return redirect(url_for('habilidades_deus'))

@app.route("/oficios")
def oficios():
    logado = current_user.is_authenticated
    adm = logado and current_user.role == Usuario.ROLES['ADM']

    oficios = Oficio.query.order_by(Oficio.nome).all()

    return render_template('oficio.html',
                           logado=logado,
                           adm=adm,
                           oficios=oficios)


@app.route("/oficios/novo", methods=["GET", "POST"])
def admin_novo_oficio():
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
            return redirect(url_for('oficios'))

    return render_template("wiki/oficio_form.html",
                           title="Adicionar ofício",
                           formulario=formulario,
                           acao="Adicionar ofício")


@app.route("/admin/oficios/<int:oficio_id>/editar", methods=["GET", "POST"])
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
            return redirect(url_for('oficios'))

    return render_template("wiki/oficio_form.html",
                           title="Editar ofício",
                           formulario=formulario,
                           acao="Salvar alterações",
                           oficio=oficio)


@app.route("/admin/oficios/<int:oficio_id>/excluir", methods=["POST"])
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
        return redirect(url_for('oficios'))

    try:
        db.session.delete(oficio)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Erro ao excluir ofício %s", oficio.id)
        flash("Não foi possível excluir o ofício.", "error")
    else:
        flash("Ofício excluído com sucesso.", "success")
    return redirect(url_for('oficios'))



@app.route("/ficha/<id>")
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



@app.route("/login", methods=["GET", "POST"])
def login():
    formulario = LoginForm()
    if formulario.validate_on_submit():
        if AuthenticationService.login(formulario):
            flash("Login efetuado com sucesso.", "success")
            next_page = request.args.get('next')
            if not next_page:
                next_page = url_for('home')
            return redirect(next_page)
        flash("Usuário ou senha inválidos.", "error")
    elif request.method == "POST":
        flash("Não foi possível efetuar o login. Verifique os dados informados.", "error")
    return render_template('login.html', title='Login', form=formulario)

@app.route("/wiki/habilidades-raca")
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


@app.route("/admin/habilidades-raca/nova", methods=["GET", "POST"])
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
            return redirect(url_for('hab_raca'))

    return render_template(
        "wiki/hab_raca_form.html",
        title="Adicionar habilidade de raça",
        formulario=formulario,
        acao="Adicionar habilidade"
    )


@app.route("/admin/habilidades-raca/<int:habilidade_id>/editar", methods=["GET", "POST"])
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
            return redirect(url_for('hab_raca'))

    return render_template(
        "wiki/hab_raca_form.html",
        title="Editar habilidade de raça",
        formulario=formulario,
        acao="Salvar alterações",
        habilidade=habilidade
    )


@app.route("/admin/habilidades-raca/<int:habilidade_id>/excluir", methods=["POST"])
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

    return redirect(url_for('hab_raca'))

@app.route('/logout')
@login_required
def logout():
    success = AuthenticationService.logout()
    if not success:
        flash("Erro ao efetuar logout!", category = "error")
    return redirect(url_for('home'))

@app.route('/cadastrar', methods=['GET', 'POST'])
def cadastrar():
    formulario = CadastroForm()
    if formulario.validate_on_submit():
        sucesso = UsuarioService.salvar(formulario)
        if sucesso:
            flash("Cadastro efetuado com sucesso. Faça login para continuar.", "success")
            return redirect(url_for('login'))
        else:
            flash("Erro ao cadastrar o novo usuário!", category = "error")
            return render_template("cadastro.html", form=formulario)
    if request.method == "POST":
        flash("Não foi possível concluir o cadastro. Verifique os dados informados.", "error")
    return render_template("cadastro.html", form=formulario, title="Cadastro de Usuário")


@app.route("/wiki")
@login_required
def wiki():
    adm = current_user.role == Usuario.ROLES['ADM']
    nome = current_user.username
    usuarios = UsuarioService.listar().all() if adm else []
    racas = Raca.query.order_by(Raca.nome).all()
    return render_template("wiki.html",
                           title="Administração",
                           adm=adm,
                           nome=nome,
                           usuarios=usuarios,
                           racas=racas)


@app.route("/admin/usuarios/<int:usuario_id>/editar", methods=["GET", "POST"])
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


@app.route("/admin/usuarios/<int:usuario_id>/excluir", methods=["POST"])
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


@app.route("/admin/usuarios/<int:usuario_id>/promover", methods=["POST"])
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


@app.route("/admin/usuarios/<int:usuario_id>/rebaixar", methods=["POST"])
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

@app.errorhandler(403)
def erro_403(e):
    return render_template('403.html'), 403

@app.errorhandler(404)
def erro_404(e):
    return render_template('404.html'), 404