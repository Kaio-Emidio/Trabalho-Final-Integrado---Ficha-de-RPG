import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils import URL, TesteComUsuarios


class TestLogout(TesteComUsuarios):
    def test_logout(self):
        self.logar_como_usuario()

        self.pagina.locator("a.nav-link", has_text="Logout").click()
        self.assertEqual(self.pagina.url, f"{URL}/")
        # Menu volta a mostrar Login e Cadastro.
        self.assertTrue(self.pagina.locator("a.nav-link", has_text="Login").is_visible())
        self.assertTrue(self.pagina.locator("a.nav-link", has_text="Cadastro").is_visible())


if __name__ == "__main__":
    unittest.main()
