import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils import FORMULARIOS, URL, TesteComUsuarios


class TestUsuarioSemBotaoAdicionar(TesteComUsuarios):
    def test_usuario_padrao_nao_ve_botao_adicionar(self):
        self.logar_como_usuario()

        for nome, lista, formulario in FORMULARIOS:
            with self.subTest(aba=nome):
                self.pagina.goto(f"{URL}{lista}")
                self.assertEqual(self.pagina.url, f"{URL}{lista}")
                self.assertEqual(
                    self.pagina.locator(f'a[href="{formulario}"]').count(), 0)


if __name__ == "__main__":
    unittest.main()
