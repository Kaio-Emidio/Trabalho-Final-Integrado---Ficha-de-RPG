"""
Configuração e funções de apoio dos testes de sistema (Playwright).

ANTES DE RODAR: o servidor precisa estar no ar em http://127.0.0.1:5000
    flask run          (ou o comando que você já usa para subir o site)

Variáveis de ambiente opcionais:
    HEADLESS=1              oculta a janela do navegador (padrão: janela visível)
    SLOW_MO=1500            atraso (ms) entre as ações (padrão: 0)
    ADM_USUARIO / ADM_SENHA usa um ADM que você já tem, em vez de criar um
"""
import os
import unittest
import urllib.request
from random import randint

from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:5000"
HEADLESS_VALUE = os.getenv("HEADLESS", "0").strip()
if HEADLESS_VALUE not in {"0", "1"}:
    raise ValueError("HEADLESS deve ser '0' (com janela) ou '1' (sem janela).")
HEADLESS = HEADLESS_VALUE == "1"
SLOW_MO = int(os.getenv("SLOW_MO", "0"))
SENHA = "12345"

# Páginas protegidas por @login_required.
PAGINAS_PROTEGIDAS = [
    "/wiki",
    "/talentos",
    "/habilidades-deus",
    "/wiki/habilidades-raca",
    "/wiki/habilidades-classe",
]

# Páginas que qualquer visitante pode abrir.
PAGINAS_PUBLICAS = ["/", "/racas", "/classes", "/defeitos", "/oficios"]

# (nome da aba, link do card em /wiki, título <h1> da página)
ABAS = [
    ("Raças", "/racas", "Enciclopédia de raças"),
    ("Habilidades de Raça", "/wiki/habilidades-raca", "Habilidades de Raças"),
    ("Classes", "/classes", "Enciclopédia de classes"),
    ("Habilidades de Classe", "/wiki/habilidades-classe", "Habilidades de classes"),
    ("Defeitos", "/defeitos", "Enciclopédia de defeitos"),
    ("Talentos", "/talentos", "Enciclopédia de Talento"),
    ("Habilidades de Deus", "/habilidades-deus", "Enciclopédia de Habilitações Divinas"),
    ("Ofícios", "/oficios", "Enciclopédia de ofícios"),
]

# (nome, página da lista, link do botão "Adicionar" -> formulário)
FORMULARIOS = [
    ("Raça", "/racas", "/admin/racas/nova"),
    ("Habilidade de Raça", "/wiki/habilidades-raca", "/admin/habilidades-raca/nova"),
    ("Classe", "/classes", "/classes/nova"),
    ("Habilidade de Classe", "/wiki/habilidades-classe", "/admin/habilidades-classe/nova"),
    ("Defeito", "/defeitos", "/defeitos/novo"),
    ("Talento", "/talentos", "/admin/talentos/novo"),
    ("Habilidade de Deus", "/habilidades-deus", "/admin/habilidades-deus/novo"),
    ("Ofício", "/oficios", "/oficios/novo"),
]


_usuario_padrao = None
_adm = None


def verificar_servidor():
    """Falha logo no início, com mensagem clara, se o site não estiver no ar."""
    try:
        urllib.request.urlopen(URL, timeout=3)
    except Exception as erro:  # noqa: BLE001
        raise RuntimeError(
            f"O servidor não respondeu em {URL}. "
            "Suba o site (flask run) antes de rodar os testes.") from erro


def sufixo():
    return randint(0, 999999)


def cadastrar(pagina, usuario, senha=SENHA, confirmacao=None):
    """Preenche e envia o formulário de cadastro."""
    pagina.goto(f"{URL}/cadastrar")
    pagina.locator("#username").fill(usuario)
    pagina.locator("#email").fill(f"{usuario}@example.com")
    pagina.locator("#password").fill(senha)
    pagina.locator("#password_conf").fill(confirmacao or senha)
    pagina.locator("#submit").click()


def logar(pagina, usuario, senha=SENHA):
    """Preenche e envia o formulário de login."""
    pagina.goto(f"{URL}/login")
    pagina.locator("#username").fill(usuario)
    pagina.locator("#password").fill(senha)
    pagina.locator("#submit").click()


def obter_usuario_padrao():
    """Cria (uma vez por execução) um usuário padrão pela tela de cadastro."""
    global _usuario_padrao
    if _usuario_padrao is None:
        usuario = f"teste-{sufixo()}"
        with sync_playwright() as playwright:
            navegador = playwright.chromium.launch(
                headless=HEADLESS,
                slow_mo=SLOW_MO)
            pagina = navegador.new_page()
            cadastrar(pagina, usuario)
            navegador.close()
        _usuario_padrao = (usuario, SENHA)
    return _usuario_padrao


def obter_adm():
    """
    Obtém um usuário ADM. O cadastro pela tela sempre cria usuário padrão,
    então o ADM é criado direto no banco. Se isso não for possível, usa
    "User" / "12345".
    """
    global _adm
    if _adm is not None:
        return _adm

    if os.getenv("ADM_USUARIO"):
        _adm = (os.getenv("ADM_USUARIO"), os.getenv("ADM_SENHA", SENHA))
        return _adm

    try:
        from werkzeug.security import generate_password_hash

        from app import app, db
        from app.models.usuario import Usuario

        usuario = f"adm-teste-{sufixo()}"
        with app.app_context():
            db.session.add(Usuario(
                username=usuario,
                email=f"{usuario}@example.com",
                password_hash=generate_password_hash(SENHA),
                role=Usuario.ROLES["ADM"],
            ))
            db.session.commit()
        _adm = (usuario, SENHA)
    except Exception as erro:  # noqa: BLE001
        print(f"\n[aviso] Não foi possível criar um ADM no banco ({erro}). "
              "Usando User / 12345.")
        _adm = ("User", "12345")
    return _adm


class TestePlaywright(unittest.TestCase):
    """Abre um navegador novo para cada teste e fecha no final."""

    def setUp(self):
        self.playwright = sync_playwright().start()
        self.navegador = self.playwright.chromium.launch(
            headless=HEADLESS,
            slow_mo=SLOW_MO)
        self.pagina = self.navegador.new_page()
        self.pagina.set_default_timeout(10000)

    def tearDown(self):
        self.navegador.close()
        self.playwright.stop()

    def logar_como_usuario(self):
        usuario, senha = self.usuario_padrao
        logar(self.pagina, usuario, senha)
        self.assertEqual(self.pagina.url, f"{URL}/")

    def logar_como_adm(self):
        usuario, senha = self.adm
        logar(self.pagina, usuario, senha)
        self.assertEqual(self.pagina.url, f"{URL}/")


class TesteComUsuarios(TestePlaywright):
    """Garante um usuário padrão e um ADM antes dos testes da classe."""

    @classmethod
    def setUpClass(cls):
        verificar_servidor()
        cls.usuario_padrao = obter_usuario_padrao()
        cls.adm = obter_adm()

    def percorrer_abas(self):
        """Entra na Wiki, abre cada aba pelo card e volta."""
        self.pagina.locator("a.nav-link", has_text="Wiki").click()
        self.assertEqual(self.pagina.url, f"{URL}/wiki")

        for nome, caminho, titulo in ABAS:
            with self.subTest(aba=nome):
                self.pagina.locator(f'a[href="{caminho}"]').click()
                self.assertEqual(self.pagina.url, f"{URL}{caminho}")
                self.assertIn(titulo, self.pagina.locator("h1").inner_text())

                # Botão Voltar leva de volta ao painel da Wiki.
                self.pagina.locator("a", has_text="Voltar").click()
                self.assertEqual(self.pagina.url, f"{URL}/wiki")


class TesteAdm(TesteComUsuarios):
    """Já começa logado como ADM e tem o passo a passo de adicionar registros."""

    def setUp(self):
        super().setUp()
        self.logar_como_adm()
        self.n = sufixo()

    def adicionar(self, lista, formulario, campos, selecoes=None):
        """Abre a lista, clica em Adicionar, preenche, salva e devolve a tabela."""
        self.pagina.goto(f"{URL}{lista}")
        self.pagina.locator(f'a[href="{formulario}"]').click()
        self.assertEqual(self.pagina.url, f"{URL}{formulario}")

        for seletor, valor in campos.items():
            self.pagina.locator(seletor).fill(str(valor))
        for seletor, rotulo in (selecoes or {}).items():
            self.pagina.locator(seletor).select_option(label=rotulo)

        # Salvar: volta para a lista com mensagem de sucesso.
        self.pagina.locator("#submit").click()
        self.assertEqual(self.pagina.url, f"{URL}{lista}")
        self.assertTrue(self.pagina.locator(".alert-success").is_visible())

        # O novo registro aparece na tabela.
        return self.pagina.locator("table").inner_text()
