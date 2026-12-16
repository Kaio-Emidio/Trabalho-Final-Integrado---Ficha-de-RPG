from app import app, db
from flask import render_template
from flask_login import current_user, login_required
from app.services.UsuarioService import UsuarioService
from app.models.personagem import Personagem
from app.models.usuario import Usuario
from app.models.raca import Raca

# ============================================================
# PÁGINAS PRINCIPAIS
# ============================================================


@app.route("/")
def home():
    logado = current_user.is_authenticated
    adm = logado and current_user.role == Usuario.ROLES['ADM']
    personagens = []
    if logado:
        personagens = db.session.scalars(
            db.select(Personagem)
            .where(Personagem.id_usuario == current_user.id)
            .order_by(Personagem.id.desc())
        ).all()

    return render_template('index.html',
                           logado = logado,
                           adm=adm,
                           personagens=personagens)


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

