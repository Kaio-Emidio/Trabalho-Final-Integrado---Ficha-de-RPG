import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils import URL, TesteComUsuarios, logar, sufixo


class TestCadastrarUsuario(TesteComUsuarios):
    def test_cadastrar_usuario(self):
        # Página inicial e menu Cadastro.
        self.pagina.goto(f"{URL}/")
        self.pagina.locator("a.nav-link", has_text="Cadastro").click()
        self.assertEqual(self.pagina.url, f"{URL}/cadastrar")

        # Preenchimento do formulário.
        usuario = f"teste-{sufixo()}"
        self.pagina.locator("#username").fill(usuario)
        self.pagina.locator("#email").fill(f"{usuario}@example.com")
        self.pagina.locator("#password").fill("12345")
        self.pagina.locator("#password_conf").fill("12345")

        # Salvar e verificar o redirecionamento para o login.
        self.pagina.locator("#submit").click()
        self.assertEqual(self.pagina.url, f"{URL}/login")
        self.assertIn("Cadastro efetuado com sucesso",
                      self.pagina.locator(".alert-success").inner_text())

        # O usuário recém-criado consegue entrar.
        logar(self.pagina, usuario, "12345")
        self.assertEqual(self.pagina.url, f"{URL}/")


if __name__ == "__main__":
    unittest.main()
