import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils import URL, TesteComUsuarios, cadastrar


class TestCadastroUsuarioRepetido(TesteComUsuarios):
    def test_cadastro_com_usuario_repetido(self):
        usuario, _ = self.usuario_padrao
        cadastrar(self.pagina, usuario)

        self.assertEqual(self.pagina.url, f"{URL}/cadastrar")
        self.assertIn("Nome de usuário já cadastrado",
                      self.pagina.locator(".text-danger").first.inner_text())


if __name__ == "__main__":
    unittest.main()
