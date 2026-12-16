from flask import (
    Blueprint, abort, flash, jsonify, redirect,
    render_template, request, url_for
)
from flask_login import current_user, login_required
from sqlalchemy.exc import SQLAlchemyError

from app import db
from app.forms.bloco_central_form import (
    ConfigConjuracaoForm,
    DinheiroForm,
    HabilidadeOutraForm,
    ItemInventarioForm,
    SobrePersonagemForm,
)
from app.forms.ficha_criacao_form import FichaCriacaoForm
from app.forms.modals_ficha.modal_atributos_form import ModalAtributosForm
from app.forms.modals_ficha.modal_camov_form import ModalCaMovForm
from app.forms.modals_ficha.modal_perfil_form import ModalPerfilForm
from app.forms.modals_ficha.modal_pericias_form import ModalPericiasForm
from app.models import (
    Alinhamento,
    Atributo,
    Classe,
    Deus,
    Oficio,
    Personagem,
    Personagem_Atributo,
    Raca,
)
from app.services.FichaService import FichaService
from app.services.ImagemService import ImagemService

ficha_bp = Blueprint("ficha", __name__)

NOMES_ATRIBUTOS_CHAVE = {
    "FOR": "Força",
    "DES": "Destreza",
    "CON": "Constituição",
    "INT": "Inteligência",
    "SAB": "Sabedoria",
    "CAR": "Carisma",
}

@ficha_bp.app_template_global()
def foto_personagem(id_ficha):
    """Usada nos templates: {{ foto_personagem(ficha.id) }}"""
    return ImagemService.url_foto(id_ficha)
ALINHAMENTOS_PADRAO = (
    "Leal e Bom",
    "Neutro e Bom",
    "Caótico e Bom",
    "Leal e Neutro",
    "Neutro",
    "Caótico e Neutro",
    "Leal e Mau",
    "Neutro e Mau",
    "Caótico e Mau",
)

# Configuração dos atributos:
# (código do formulário, nome no banco, sigla exibida, classe CSS do separador)
ATRIBUTOS = (
    ("for", "Força", "For", "separador-coluna"),
    ("des", "Destreza", "Des", "separador2"),
    ("con", "Constituição", "Con", "separador3"),
    ("int", "Inteligência", "Int", "separador2"),
    ("sab", "Sabedoria", "Sab", "separador-coluna"),
    ("car", "Carisma", "Car", ""),
)

PROGRESSAO_CONJURADOR_COMPLETO = {
    1: (4, 1),
    2: (6, 1),
    3: (9, 2),
    4: (12, 2),
    5: (18, 3),
    6: (23, 3),
    7: (29, 4),
    8: (34, 4),
    9: (40, 5),
    10: (45, 5),
    11: (51, 6),
    12: (56, 6),
    13: (62, 7),
    14: (67, 7),
    15: (73, 8),
    16: (78, 8),
    17: (84, 9),
    18: (89, 9),
    19: (95, 9),
    20: (100, 9),
}

PROGRESSAO_MEIO_CONJURADOR = {
    1: (3, 1),
    2: (4, 1),
    3: (5, 1),
    4: (6, 1),
    5: (8, 2),
    6: (12, 2),
    7: (14, 2),
    8: (18, 2),
    9: (20, 3),
    10: (22, 3),
    11: (25, 3),
    12: (28, 3),
    13: (30, 4),
    14: (32, 4),
    15: (35, 4),
    16: (38, 4),
    17: (40, 5),
    18: (45, 5),
    19: (48, 5),
    20: (50, 5),
}

# -----------------------------------------------------------------------------
# Funções auxiliares
# -----------------------------------------------------------------------------

def _modificador(valor):
    """Calcula o modificador no padrão D&D."""
    return (valor - 10) // 2


def _bonus_proficiencia(nivel):
    """Retorna o bônus de proficiência de D&D 5e para o nível informado."""
    nivel = max(1, nivel or 1)
    return 2 + ((nivel - 1) // 4)


def _id_opcional(valor):
    return valor if valor and valor > 0 else None


def _garantir_atributos():
    existentes = {
        item.nome: item
        for item in db.session.scalars(db.select(Atributo)).all()
    }
    novos = [
        Atributo(nome=nome)
        for _codigo, nome, *_ in ATRIBUTOS
        if nome not in existentes
    ]
    if novos:
        db.session.add_all(novos)
        db.session.commit()
        existentes.update({item.nome: item for item in novos})
    return existentes


def _atributos_da_ficha(ficha):
    """
    Monta os valores exibidos no painel de atributos.

    Valor final = valor base + bônus extra.
    Modificador = regra D&D: floor((valor final - 10) / 2).
    Salvaguarda = modificador + proficiência (se houver) + bônus extra.
    """
    por_nome = {item.atributo.nome: item for item in ficha.atributos}
    bonus_proficiencia = _bonus_proficiencia(ficha.nivel)

    resultado = {}
    for codigo, nome, *_ in ATRIBUTOS:
        item = por_nome.get(nome)

        valor_base = item.valor if item else 10
        outro_bonus = item.outro_bonus if item else 0
        valor_total = valor_base + outro_bonus
        modificador = _modificador(valor_total)

        proficiente = bool(item and item.proficiencia_salvaguarda)
        bonus_salvaguarda = item.outro_bonus_salvaguarda if item else 0
        bonus_prof = bonus_proficiencia if proficiente else 0
        salvaguarda = modificador + bonus_prof + bonus_salvaguarda

        resultado[codigo] = {
            "valor_base": valor_base,
            "outro_bonus": outro_bonus,
            "valor": valor_total,
            "mod": modificador,
            "prof": proficiente,
            "bonus_proficiencia": bonus_prof,
            "outro_bonus_salvaguarda": bonus_salvaguarda,
            "salv": salvaguarda,
        }

    return resultado


def _garantir_alinhamentos():
    if db.session.scalar(db.select(Alinhamento).limit(1)) is None:
        db.session.add_all(
            Alinhamento(nome=nome)
            for nome in ALINHAMENTOS_PADRAO
        )
        db.session.commit()


def _carregar_opcoes_perfil(formulario, com_placeholder=False):
    _garantir_alinhamentos()

    formulario.classe.choices = [
        (item.id, item.nome)
        for item in db.session.scalars(db.select(Classe).order_by(Classe.nome)).all()
    ]
    formulario.raca.choices = [
        (item.id, item.nome)
        for item in db.session.scalars(db.select(Raca).order_by(Raca.nome)).all()
    ]
    formulario.deus.choices = [
        (item.id, item.nome)
        for item in db.session.scalars(db.select(Deus).order_by(Deus.nome)).all()
    ]
    formulario.oficio.choices = [
        (item.id, item.nome)
        for item in db.session.scalars(db.select(Oficio).order_by(Oficio.nome)).all()
    ]
    formulario.alinhamento.choices = [
        (item.id, item.nome)
        for item in db.session.scalars(
            db.select(Alinhamento).order_by(Alinhamento.nome)
        ).all()
    ]

    if com_placeholder:
        for campo in (
            formulario.classe,
            formulario.raca,
            formulario.deus,
            formulario.oficio,
            formulario.alinhamento,
        ):
            campo.choices = [(0, "Selecione...")] + campo.choices

def _calcular_vida_maxima(ficha, modificador_constituicao):
    if not ficha.classe:
        return 0

    nivel = max(ficha.nivel or 1, 1)

    vida_inicial = ficha.classe.vida_inicial
    vida_por_nivel = ficha.classe.vida_por_nivel

    modificador = modificador_constituicao or 0

    return (
        vida_inicial
        + modificador
        + (nivel - 1) * (vida_por_nivel + modificador)
    )

def _calcular_mana(ficha):
    nivel = max(ficha.nivel or 1, 1)

    if not ficha.classe:
        return {
            "mana_maxima": 0,
            "maior_nivel_magia": 0,
        }

    if ficha.meio_conjurador:
        progressao = PROGRESSAO_MEIO_CONJURADOR
    elif ficha.classe.conjurador:
        # A classificação da classe será verificada aqui.
        progressao = PROGRESSAO_CONJURADOR_COMPLETO
    else:
        return {
                    "mana_maxima": 0,
                    "maior_nivel_magia": 0,
                }

    mana, maior_nivel = progressao[nivel]

    return {
        "mana_maxima": mana,
        "maior_nivel_magia": maior_nivel,
    }

# -----------------------------------------------------------------------------
# Visualização e edição de ficha
# -----------------------------------------------------------------------------

@ficha_bp.route("/ficha/<int:ficha_id>", methods=["GET", "POST"])
@login_required
def procurar_ficha(ficha_id):
    ficha = db.session.get(Personagem, ficha_id)
    if ficha is None:
        abort(404)
    if ficha.id_usuario != current_user.id:
        abort(403)

    logado = current_user.is_authenticated
    modal_perfil = ModalPerfilForm()
    _carregar_opcoes_perfil(modal_perfil, com_placeholder=True)

    if not modal_perfil.is_submitted():
        modal_perfil.nome.data = ficha.nome or ""
        modal_perfil.alcunha.data = ficha.alcunha or ""
        modal_perfil.nivel.data = ficha.nivel or 1
        modal_perfil.classe.data = ficha.id_classe or 0
        modal_perfil.raca.data = ficha.id_raca or 0
        modal_perfil.deus.data = ficha.id_deus or 0
        modal_perfil.oficio.data = ficha.id_oficio or 0
        modal_perfil.alinhamento.data = ficha.id_alinhamento or 0
        modal_perfil.jogador.data = (
            ficha.jogador.username if ficha.jogador else ""
        )

    if request.method == "POST" and request.form.get("form_origem") == "perfil":
        if modal_perfil.validate_on_submit():
            try:
                ficha.nome = modal_perfil.nome.data.strip()
                ficha.alcunha = (modal_perfil.alcunha.data or "").strip() or None
                ficha.nivel = modal_perfil.nivel.data
                ficha.id_classe = _id_opcional(modal_perfil.classe.data)
                ficha.id_raca = _id_opcional(modal_perfil.raca.data)
                ficha.id_deus = _id_opcional(modal_perfil.deus.data)
                ficha.id_oficio = _id_opcional(modal_perfil.oficio.data)
                ficha.id_alinhamento = modal_perfil.alinhamento.data
                db.session.commit()

                if modal_perfil.foto.data:
                    ImagemService.salvar_foto(ficha.id, modal_perfil.foto.data)

                flash("Perfil atualizado com sucesso!", "success")
                return redirect(url_for("ficha.procurar_ficha", ficha_id=ficha.id))
            except (SQLAlchemyError, OSError):
                db.session.rollback()
                flash("Não foi possível atualizar o perfil.", "error")
        else:
            flash("Verifique os campos do perfil.", "error")

    atributos_atuais = _atributos_da_ficha(ficha)
    modal_atb = ModalAtributosForm()

    if request.form.get("form_origem") != "atributos":
        for codigo, _nome, *_ in ATRIBUTOS:
            dados = atributos_atuais[codigo]
            getattr(modal_atb, f"valor_{codigo}").data = dados["valor_base"]
            getattr(modal_atb, f"outro_bon_{codigo}").data = dados["outro_bonus"]
            getattr(modal_atb, f"salv_prof_{codigo}").data = dados["prof"]
            getattr(modal_atb, f"outro_bon_salv_{codigo}").data = (
                dados["outro_bonus_salvaguarda"]
            )

    if request.method == "POST" and request.form.get("form_origem") == "atributos":
        if modal_atb.validate_on_submit():
            try:
                atributos_catalogo = _garantir_atributos()
                por_nome_relacao = {
                    item.atributo.nome: item for item in ficha.atributos
                }

                for codigo, nome_atb, *_ in ATRIBUTOS:
                    novo_valor = getattr(modal_atb, f"valor_{codigo}").data
                    novo_bonus = getattr(modal_atb, f"outro_bon_{codigo}").data
                    nova_prof = bool(
                        getattr(modal_atb, f"salv_prof_{codigo}").data
                    )
                    novo_bonus_salv = getattr(
                        modal_atb, f"outro_bon_salv_{codigo}"
                    ).data

                    relacao = por_nome_relacao.get(nome_atb)
                    if relacao is None:
                        relacao = Personagem_Atributo(
                            personagem=ficha,
                            atributo=atributos_catalogo[nome_atb],
                        )
                        db.session.add(relacao)
                        por_nome_relacao[nome_atb] = relacao

                    relacao.valor = novo_valor if novo_valor is not None else 10
                    relacao.outro_bonus = novo_bonus if novo_bonus is not None else 0
                    relacao.proficiencia_salvaguarda = nova_prof
                    relacao.outro_bonus_salvaguarda = (
                        novo_bonus_salv if novo_bonus_salv is not None else 0
                    )

                db.session.commit()
                flash("Atributos e salvaguardas atualizados com sucesso!", "success")
                return redirect(url_for("ficha.procurar_ficha", ficha_id=ficha.id))
            except SQLAlchemyError:
                db.session.rollback()
                flash("Não foi possível atualizar os atributos.", "error")
        else:
            flash("Verifique os valores informados nos atributos.", "error")

    atributos_ficha = _atributos_da_ficha(ficha)

    # VIDA
    modificador_constituicao = atributos_ficha["con"]["mod"] or 0

    vida_maxima = _calcular_vida_maxima(
        ficha,
        modificador_constituicao
    )

    # MANA
    mana_info = _calcular_mana(ficha)
    mana_maxima = mana_info["mana_maxima"]
    maior_nivel_magia = mana_info["maior_nivel_magia"]

    modal_camov = ModalCaMovForm()

    relacoes_pericias = getattr(ficha, "pericias", []) or []
    modal_pericias = ModalPericiasForm(
        pericias=[
            {
                "id_pericia": rel.id_pericia,
                "proficiencia": rel.proficiencia,
                "especializacao": rel.especializacao,
                "bonus_outro": rel.bonus_outro,
            }
            for rel in relacoes_pericias
        ]
    )

    form_item = ItemInventarioForm()
    form_dinheiro = DinheiroForm(obj=ficha)
    form_conj = ConfigConjuracaoForm(
        habilidade_chave="SAB",
        meio_conjurador=bool(ficha.meio_conjurador),
    )
    form_hab_outra = HabilidadeOutraForm()
    form_sobre = SobrePersonagemForm(obj=ficha)

    todas_ferramentas_hab = getattr(ficha, "ferramentas_e_habilidades", []) or []
    habilidades_por_categoria = {
        "raciais": [
            h for h in todas_ferramentas_hab
            if getattr(h, "categoria", None) == "raciais"
        ],
        "divinas": [
            h for h in todas_ferramentas_hab
            if getattr(h, "categoria", None) == "divinas"
        ],
        "classe": [
            h for h in todas_ferramentas_hab
            if getattr(h, "categoria", None) == "classe"
        ],
        "talentos": getattr(ficha, "talentos", []) or [],
        "defeitos": getattr(ficha, "defeitos", []) or [],
        "outros": [
            h for h in todas_ferramentas_hab
            if getattr(h, "categoria", None) == "outros"
        ],
    }

    hab_chave_codigo = form_conj.habilidade_chave.data or "SAB"
    conj_info = {
        "habilidade_chave_nome": NOMES_ATRIBUTOS_CHAVE.get(
            hab_chave_codigo, "Sabedoria"
        ),
        "bonus_ataque": "+4",
        "cd": 12,
        "maior_nivel": 1,
        "mana_maxima": ficha.mana_atual if ficha.mana_atual is not None else 4,
        "meio_conjurador": bool(ficha.meio_conjurador),
    }

    return render_template(
        "ficha.html",
        logado=logado,
        ficha=ficha,
        atributos_ficha=atributos_ficha,
        nome=ficha.nome or "",
        modal_perfil=modal_perfil,
        modal_atb=modal_atb,
        modal_camov=modal_camov,
        modal_pericias=modal_pericias,
        pericias_personagem=relacoes_pericias,
        form_item=form_item,
        form_dinheiro=form_dinheiro,
        form_conj=form_conj,
        form_hab_outra=form_hab_outra,
        form_sobre=form_sobre,
        habilidades_por_categoria=habilidades_por_categoria,
        vida_maxima=vida_maxima,
        vida_atual=ficha.vida_atual or 0,
        vida_temporaria=ficha.vida_temporaria or 0,
        mana_maxima=mana_maxima,
        mana_atual=ficha.mana_atual or 0,
        maior_nivel_magia=maior_nivel_magia,
        conj_info=conj_info,
    )


# -----------------------------------------------------------------------------
# Criação de ficha
# -----------------------------------------------------------------------------

@ficha_bp.route("/ficha/criar", methods=["GET", "POST"])
@login_required
def criar_ficha():
    form = FichaCriacaoForm()
    _carregar_opcoes_perfil(form, com_placeholder=True)

    if form.validate_on_submit():
        ficha = Personagem(
            id_usuario=current_user.id,
            nome=form.nome.data.strip(),
            alcunha=(form.alcunha.data or "").strip() or None,
            id_classe=_id_opcional(form.classe.data),
            id_raca=_id_opcional(form.raca.data),
            id_deus=_id_opcional(form.deus.data),
            id_oficio=_id_opcional(form.oficio.data),
            id_alinhamento=form.alinhamento.data,
            nivel=1,
            vida_atual=form.vida_atual.data,
            vida_temporaria=form.vida_temporaria.data,
            mana_atual=form.mana_atual.data,
            dados_vida=form.dados_vida.data,
        )

        try:
            atributos = _garantir_atributos()
            for codigo, nome, *_ in ATRIBUTOS:
                valor = getattr(form, f"valor_{codigo}").data
                ficha.atributos.append(
                    Personagem_Atributo(
                        atributo=atributos[nome],
                        valor=valor if valor is not None else 10,
                        proficiencia_salvaguarda=getattr(
                            form, f"salv_prof_{codigo}"
                        ).data,
                    )
                )

            if not FichaService.salvar(ficha):
                flash("Não foi possível criar a ficha.", "error")
            else:
                foto_salva = True
                if form.foto.data:
                    try:
                        foto_salva = ImagemService.salvar_foto(
                            ficha.id,
                            form.foto.data,
                        )
                    except OSError:
                        foto_salva = False

                if foto_salva:
                    flash("Ficha criada com sucesso.", "success")
                else:
                    flash(
                        "Ficha criada, mas não foi possível salvar a foto. "
                        "Tente enviá-la novamente pelo perfil.",
                        "error",
                    )
                return redirect(
                    url_for(
                        "ficha.procurar_ficha",
                        ficha_id=ficha.id,
                    )
                )
        except SQLAlchemyError:
            db.session.rollback()
            flash("Não foi possível criar a ficha.", "error")

    return render_template(
        "criar_ficha.html",
        logado=current_user.is_authenticated,
        criando=True,
        form=form,
        atributos_cfg=ATRIBUTOS,
        jogador_nome=current_user.username,
    )


# -----------------------------------------------------------------------------
# Exclusão de ficha
# -----------------------------------------------------------------------------

@ficha_bp.route("/ficha/<int:ficha_id>/excluir", methods=["POST"])
@login_required
def excluir_ficha(ficha_id):
    personagem = Personagem.query.get_or_404(ficha_id)

    if personagem.id_usuario != current_user.id:
        abort(403)

    try:
        mapper = db.inspect(Personagem)
        for rel in mapper.relationships:
            if rel.direction.name == "ONETOMANY":
                filhos = getattr(personagem, rel.key)
                if filhos:
                    for item in list(filhos):
                        db.session.delete(item)

        db.session.flush()
        db.session.delete(personagem)
        db.session.commit()
        ImagemService.remover_foto(ficha_id)
        flash("Personagem excluído com sucesso!", "success")
    except SQLAlchemyError as e:
        db.session.rollback()
        print("ERRO AO EXCLUIR PERSONAGEM:", e)
        flash("Erro ao excluir o personagem.", "danger")

    return redirect(url_for("home"))

@ficha_bp.route("/ficha/<int:ficha_id>/atualizar-recursos", methods=["POST"])
@login_required
def atualizar_recursos(ficha_id):
    ficha = db.session.get(Personagem, ficha_id)

    if ficha is None:
        abort(404)

    if ficha.id_usuario != current_user.id:
        abort(403)

    dados = request.get_json(silent=True)

    if not isinstance(dados, dict):
        return jsonify({
            "sucesso": False,
            "mensagem": "Dados inválidos."
        }), 400

    campos_permitidos = {
        "vida_atual",
        "vida_temporaria",
        "mana_atual",
        "dados_vida",
    }

    try:
        for campo, valor in dados.items():

            if campo not in campos_permitidos:
                return jsonify({
                    "sucesso": False,
                    "mensagem": "Campo não permitido."
                }), 400

            if valor is None or valor == "":
                setattr(ficha, campo, None)
            else:
                valor = int(valor)

                if valor < 0:
                    return jsonify({
                        "sucesso": False,
                        "mensagem": "O valor não pode ser negativo."
                    }), 400

                setattr(ficha, campo, valor)

        db.session.commit()

        return jsonify({
            "sucesso": True,
            "mensagem": "Recurso atualizado com sucesso."
        })

    except (ValueError, TypeError):
        db.session.rollback()

        return jsonify({
            "sucesso": False,
            "mensagem": "Informe um número válido."
        }), 400

    except SQLAlchemyError:
        db.session.rollback()

        return jsonify({
            "sucesso": False,
            "mensagem": "Erro ao salvar os dados."
        }), 500