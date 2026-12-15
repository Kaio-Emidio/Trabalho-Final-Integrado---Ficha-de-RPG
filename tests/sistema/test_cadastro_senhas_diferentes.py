import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils import URL, TesteComUsuarios, cadastrar, sufixo


class TestCadastroSenhasDiferentes(TesteComUsuarios):
    def test_cadastro_com_senhas_diferentes(self):
        usuario = f"teste-{sufixo()}"
        cadastrar(self.pagina, usuario, senha="12345", confirmacao="54321")

        # Continua no cadastro e mostra o erro.
        self.assertEqual(self.pagina.url, f"{URL}/cadastrar")
        self.assertIn("Não foi possível concluir o cadastro",
                      self.pagina.locator(".alert-danger").inner_text())
        self.assertIn("As senhas não coincidem",
                      self.pagina.locator(".text-danger").first.inner_text())


if __name__ == "__main__":
    unittest.main()
