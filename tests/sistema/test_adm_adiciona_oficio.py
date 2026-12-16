import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils import TesteAdm


class TestAdmAdicionaOficio(TesteAdm):
    def test_adm_adiciona_oficio(self):
        nome = f"Oficio {self.n}"
        tabela = self.adicionar("/oficios", "/oficios/novo", {
            "#nome": nome, "#ferramentas": "Martelo", "#descricao": "Descrição de teste"})
        self.assertIn(nome, tabela)


if __name__ == "__main__":
    unittest.main()
