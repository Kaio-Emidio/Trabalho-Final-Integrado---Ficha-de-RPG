import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils import PAGINAS_PROTEGIDAS, URL, TesteComUsuarios


class TestPaginaProtegidaSemLogin(TesteComUsuarios):
    def test_pagina_protegida_sem_login_vai_para_o_login(self):
        for caminho in PAGINAS_PROTEGIDAS:
            with self.subTest(pagina=caminho):
                self.pagina.goto(f"{URL}{caminho}")
                self.assertTrue(self.pagina.url.startswith(f"{URL}/login"),
                                f"{caminho} abriu sem login: {self.pagina.url}")
                self.assertIn("next=", self.pagina.url)


if __name__ == "__main__":
    unittest.main()
