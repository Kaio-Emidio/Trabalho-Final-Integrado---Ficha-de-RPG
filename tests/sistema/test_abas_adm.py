import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils import TesteComUsuarios


class TestAbasAdm(TesteComUsuarios):
    def test_adm_acessa_cada_aba(self):
        self.logar_como_adm()
        self.percorrer_abas()


if __name__ == "__main__":
    unittest.main()
