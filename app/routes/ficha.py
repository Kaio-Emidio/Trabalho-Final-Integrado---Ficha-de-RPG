from flask import Blueprint, abort, flash, redirect, render_template, url_for
from flask_login import current_user, login_required
from sqlalchemy.exc import SQLAlchemyError

from app import db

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

from app.forms.bloco_central_form import (
    ConfigConjuracaoForm,
    DinheiroForm,
    HabilidadeOutraForm,
    ItemInventarioForm,
    SobrePersonagemForm,
)

NOMES_ATRIBUTOS_CHAVE = {
    "FOR": "Força",
    "DES": "Destreza",
    "CON": "Constituição",
    "INT": "Inteligência",
    "SAB": "Sabedoria",
    "CAR": "Carisma",
}

from app.services.FichaService import FichaService

ficha_bp = Blueprint("ficha", __name__)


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


# (código usado nos campos do form, nome no banco, sigla exibida, classe CSS do separador)
ATRIBUTOS = (
    ("for", "Força", "For", "separador-coluna"),
    ("des", "Destreza", "Des", "separador2"),
    ("con", "Constituição", "Con", "separador3"),
    ("int", "Inteligência", "Int", "separador2"),
    ("sab", "Sabedoria", "Sab", "separador-coluna"),
    ("car", "Carisma", "Car", ""),
)


def _modificador(valor):
    return (valor - 10) // 2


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
    por_nome = {item.atributo.nome: item for item in ficha.atributos}
    resultado = {}
    for codigo, nome, *_ in ATRIBUTOS:
        item = por_nome.get(nome)
        valor = item.valor if item else None
        resultado[codigo] = {
            "valor": valor,
            "mod": _modificador(valor) if valor is not None else None,
            "prof": bool(item and item.proficiencia_salvaguarda),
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


@ficha_bp.route("/ficha/<int:ficha_id>", methods=["GET", "POST"])
@login_required
def procurar_ficha(ficha_id):
    ficha = db.session.get(Personagem, ficha_id)
    if ficha is None:
        abort(404)
    if ficha.id_usuario != current_user.id:
        abort(403)

    atributos_ficha = _atributos_da_ficha(ficha)
    logado = current_user.is_authenticated
    modal_perfil = ModalPerfilForm(obj=ficha)
    modal_atb = ModalAtributosForm()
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

    # Separa as habilidades por categoria (ajuste conforme os campos dos seus models)
    todas_ferramentas_hab = getattr(ficha, "ferramentas_e_habilidades", []) or []
    habilidades_por_categoria = {
        "raciais": [h for h in todas_ferramentas_hab if getattr(h, "categoria", None) == "raciais"],
        "divinas": [h for h in todas_ferramentas_hab if getattr(h, "categoria", None) == "divinas"],
        "classe": [h for h in todas_ferramentas_hab if getattr(h, "categoria", None) == "classe"],
        "talentos": getattr(ficha, "talentos", []) or [],
        "defeitos": getattr(ficha, "defeitos", []) or [],
        "outros": [h for h in todas_ferramentas_hab if getattr(h, "categoria", None) == "outros"],
    }

    hab_chave_codigo = form_conj.habilidade_chave.data or "SAB"
    conj_info = {
        "habilidade_chave_nome": NOMES_ATRIBUTOS_CHAVE.get(hab_chave_codigo, "Sabedoria"),
        "bonus_ataque": "+4",
        "cd": 12,
        "maior_nivel": 1,
        "mana_maxima": ficha.mana_atual if ficha.mana_atual is not None else 4,
        "meio_conjurador": bool(ficha.meio_conjurador),
    }

    _carregar_opcoes_perfil(modal_perfil)
    modal_perfil.classe.data = ficha.id_classe
    modal_perfil.raca.data = ficha.id_raca
    modal_perfil.deus.data = ficha.id_deus
    modal_perfil.oficio.data = ficha.id_oficio
    modal_perfil.alinhamento.data = ficha.id_alinhamento

    return render_template(
        "ficha.html",
        logado=logado,
        ficha=ficha,
        atributos_ficha=atributos_ficha,
        nome="Rogerinho",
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
        conj_info=conj_info,
    )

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
            id_classe=form.classe.data or None,
            id_raca=form.raca.data or None,
            id_deus=form.deus.data or None,
            id_oficio=form.oficio.data or None,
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
                ficha.atributos.append(Personagem_Atributo(
                    atributo=atributos[nome],
                    valor=valor if valor is not None else 10,
                    proficiencia_salvaguarda=getattr(
                        form, f"salv_prof_{codigo}"
                    ).data,
                ))

            if not FichaService.salvar(ficha):
                flash("Não foi possível criar a ficha.", "error")
            else:
                flash("Ficha criada com sucesso.", "success")
                return redirect(url_for(
                    "ficha.procurar_ficha",
                    ficha_id=ficha.id,
                ))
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

@ficha_bp.route("/ficha/<int:ficha_id>/excluir", methods=["POST"])
@login_required
def excluir_ficha(ficha_id):
    personagem = Personagem.query.get_or_404(ficha_id)

    dono_id = (
        getattr(personagem, "usuario_id", None)
        or getattr(personagem, "user_id", None)
        or getattr(personagem, "id_usuario", None)
    )
    if dono_id is not None and dono_id != current_user.id:
        abort(403)

    try:
        # Remove automaticamente todos os registros dependentes de Personagem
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
        flash("Personagem excluído com sucesso!", "success")
    except SQLAlchemyError as e:
        db.session.rollback()
        print("ERRO AO EXCLUIR PERSONAGEM:", e)
        flash("Erro ao excluir o personagem.", "danger")

    return redirect(url_for("home"))