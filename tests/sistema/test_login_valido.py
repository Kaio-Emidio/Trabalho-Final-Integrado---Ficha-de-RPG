import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils import URL, TesteComUsuarios, logar


class TestLoginValido(TesteComUsuarios):
    def test_login_valido(self):
        usuario, senha = self.usuario_padrao
        logar(self.pagina, usuario, senha)

        self.assertEqual(self.pagina.url, f"{URL}/")
        self.assertIn("Login efetuado com sucesso",
                      self.pagina.locator(".alert-success").inner_text())
        # Menu passa a mostrar Logout.
        self.assertTrue(self.pagina.locator("a.nav-link", has_text="Logout").is_visible())


if __name__ == "__main__":
    unittest.main()
