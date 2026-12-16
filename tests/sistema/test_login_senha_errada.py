import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils import URL, TesteComUsuarios, logar


class TestLoginSenhaErrada(TesteComUsuarios):
    def test_login_com_senha_errada(self):
        usuario, _ = self.usuario_padrao
        logar(self.pagina, usuario, "senha-errada")

        self.assertEqual(self.pagina.url, f"{URL}/login")
        self.assertIn("Usuário ou senha inválidos",
                      self.pagina.locator(".alert-danger").inner_text())


if __name__ == "__main__":
    unittest.main()
