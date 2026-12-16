import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils import TesteAdm


class TestAdmAdicionaTalento(TesteAdm):
    def test_adm_adiciona_talento(self):
        nome = f"Talento {self.n}"
        tabela = self.adicionar("/talentos", "/admin/talentos/novo", {
            "#nome": nome, "#descricao": "Descrição de teste"})
        self.assertIn(nome, tabela)


if __name__ == "__main__":
    unittest.main()
