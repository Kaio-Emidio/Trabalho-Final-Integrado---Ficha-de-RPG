import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils import URL, TesteComUsuarios


class TestPaginaProtegidaAposLogout(TesteComUsuarios):
    def test_pagina_protegida_volta_para_o_login_depois_do_logout(self):
        self.logar_como_usuario()
        self.pagina.locator("a.nav-link", has_text="Logout").click()

        self.pagina.goto(f"{URL}/wiki")
        self.assertTrue(self.pagina.url.startswith(f"{URL}/login"))


if __name__ == "__main__":
    unittest.main()
