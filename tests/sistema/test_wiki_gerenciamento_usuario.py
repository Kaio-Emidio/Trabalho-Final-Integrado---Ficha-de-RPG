import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils import URL, TesteComUsuarios


class TestWikiGerenciamentoUsuario(TesteComUsuarios):
    def test_wiki_so_mostra_gerenciamento_de_usuario_para_adm(self):
        self.logar_como_usuario()
        self.pagina.goto(f"{URL}/wiki")
        self.assertEqual(self.pagina.get_by_text("Gerenciamento de Usuário").count(), 0)

        self.pagina.goto(f"{URL}/logout")

        self.logar_como_adm()
        self.pagina.goto(f"{URL}/wiki")
        self.assertTrue(self.pagina.get_by_text("Gerenciamento de Usuário").is_visible())


if __name__ == "__main__":
    unittest.main()
