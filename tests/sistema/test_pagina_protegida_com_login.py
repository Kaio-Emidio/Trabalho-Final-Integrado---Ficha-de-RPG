import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils import URL, TesteComUsuarios


class TestPaginaProtegidaComLogin(TesteComUsuarios):
    def test_pagina_protegida_com_login_abre(self):
        self.logar_como_usuario()

        self.pagina.goto(f"{URL}/wiki")
        self.assertEqual(self.pagina.url, f"{URL}/wiki")
        self.assertIn("Painel administrativo",
                      self.pagina.locator("h1").inner_text())


if __name__ == "__main__":
    unittest.main()
