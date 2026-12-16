import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils import URL, TesteComUsuarios, cadastrar


class TestCadastroNomeReservado(TesteComUsuarios):
    def test_cadastro_com_nome_reservado(self):
        cadastrar(self.pagina, "admin")

        self.assertEqual(self.pagina.url, f"{URL}/cadastrar")
        self.assertIn("reservado",
                      self.pagina.locator(".text-danger").first.inner_text())


if __name__ == "__main__":
    unittest.main()
