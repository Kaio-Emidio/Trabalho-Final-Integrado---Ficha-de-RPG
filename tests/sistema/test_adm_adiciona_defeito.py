import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils import TesteAdm


class TestAdmAdicionaDefeito(TesteAdm):
    def test_adm_adiciona_defeito(self):
        nome = f"Defeito {self.n}"
        tabela = self.adicionar("/defeitos", "/defeitos/novo", {
            "#nome": nome, "#descricao": "Descrição de teste"})
        self.assertIn(nome, tabela)


if __name__ == "__main__":
    unittest.main()
