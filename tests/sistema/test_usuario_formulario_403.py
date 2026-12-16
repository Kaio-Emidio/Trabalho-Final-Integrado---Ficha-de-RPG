import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils import FORMULARIOS, URL, TesteComUsuarios


class TestUsuarioFormulario403(TesteComUsuarios):
    def test_usuario_padrao_nao_abre_formulario_digitando_a_url(self):
        self.logar_como_usuario()

        for nome, lista, formulario in FORMULARIOS:
            with self.subTest(aba=nome):
                resposta = self.pagina.goto(f"{URL}{formulario}")
                self.assertEqual(resposta.status, 403)
                self.assertIn("Acesso negado", self.pagina.locator("h2").inner_text())


if __name__ == "__main__":
    unittest.main()
