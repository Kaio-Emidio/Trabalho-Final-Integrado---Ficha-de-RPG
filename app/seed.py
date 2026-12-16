from app import app, db
from app.models import Alinhamento, Atributo, Classe, Deus, Idioma, Pericia, Raca


ATRIBUTOS = (
    "Força",
    "Destreza",
    "Constituição",
    "Inteligência",
    "Sabedoria",
    "Carisma",
)

PERICIAS = (
    ("Acrobacia", "Destreza"),
    ("Adestrar Animais", "Sabedoria"),
    ("Arcanismo", "Inteligência"),
    ("Atletismo", "Força"),
    ("Atuação", "Carisma"),
    ("Enganação", "Carisma"),
    ("Furtividade", "Destreza"),
    ("História", "Inteligência"),
    ("Intimidação", "Carisma"),
    ("Intuição", "Sabedoria"),
    ("Investigação", "Inteligência"),
    ("Medicina", "Sabedoria"),
    ("Natureza", "Inteligência"),
    ("Percepção", "Sabedoria"),
    ("Persuasão", "Carisma"),
    ("Prestidigitação", "Destreza"),
    ("Religião", "Inteligência"),
    ("Sobrevivência", "Sabedoria"),
)

ALINHAMENTOS = (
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

IDIOMAS = (
    "Comum",
    "Anão",
    "Élfico",
    "Gigante",
    "Gnômico",
    "Goblin",
    "Halfling",
    "Orc",
    "Abissal",
    "Celestial",
    "Dracônico",
    "Dialeto Subterrâneo",
    "Infernal",
    "Primordial",
    "Silvestre",
    "Subcomum",
)

CLASSES_TESTE = (
    {
        "nome": "Guerreiro",
        "vida_inicial": 10,
        "vida_por_nivel": 6,
        "dado_de_vida": "d10",
    },
    {
        "nome": "Mago",
        "vida_inicial": 6,
        "vida_por_nivel": 4,
        "dado_de_vida": "d6",
    },
    {
        "nome": "Clérigo",
        "vida_inicial": 8,
        "vida_por_nivel": 5,
        "dado_de_vida": "d8",
    },
)

RACAS_TESTE = (
    {"nome": "Humano", "tipo_criatura": "Humanoide", "tamanho": "Médio"},
    {"nome": "Elfo", "tipo_criatura": "Humanoide", "tamanho": "Médio"},
    {"nome": "Anão", "tipo_criatura": "Humanoide", "tamanho": "Médio"},
)

DEUSES_TESTE = ("Auren", "Velka", "Tharos")


def _inserir_nomes_ausentes(modelo, nomes):
    existentes = set(db.session.scalars(db.select(modelo.nome)).all())
    db.session.add_all(
        modelo(nome=nome)
        for nome in nomes
        if nome not in existentes
    )


def inserir_dados_iniciais():
    _inserir_nomes_ausentes(Atributo, ATRIBUTOS)
    db.session.flush()
    atributos = {
        atributo.nome: atributo.id
        for atributo in db.session.scalars(db.select(Atributo)).all()
    }

    pericias_existentes = set(db.session.scalars(db.select(Pericia.nome)).all())
    db.session.add_all(
        Pericia(nome=nome, id_atributo=atributos[nome_atributo])
        for nome, nome_atributo in PERICIAS
        if nome not in pericias_existentes
    )

    _inserir_nomes_ausentes(Alinhamento, ALINHAMENTOS)
    _inserir_nomes_ausentes(Idioma, IDIOMAS)

    classes_existentes = set(db.session.scalars(db.select(Classe.nome)).all())
    db.session.add_all(
        Classe(**dados)
        for dados in CLASSES_TESTE
        if dados["nome"] not in classes_existentes
    )

    racas_existentes = set(db.session.scalars(db.select(Raca.nome)).all())
    db.session.add_all(
        Raca(**dados)
        for dados in RACAS_TESTE
        if dados["nome"] not in racas_existentes
    )

    _inserir_nomes_ausentes(Deus, DEUSES_TESTE)
    db.session.commit()


if __name__ == "__main__":
    with app.app_context():
        inserir_dados_iniciais()
        print("Dados iniciais inseridos.")
