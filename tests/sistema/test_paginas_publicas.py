import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils import PAGINAS_PUBLICAS, URL, TesteComUsuarios


class TestPaginasPublicas(TesteComUsuarios):
    def test_paginas_publicas_abrem_sem_login(self):
        for caminho in PAGINAS_PUBLICAS:
            with self.subTest(pagina=caminho):
                resposta = self.pagina.goto(f"{URL}{caminho}")
                self.assertEqual(resposta.status, 200)
                self.assertEqual(self.pagina.url, f"{URL}{caminho}")


if __name__ == "__main__":
    unittest.main()
