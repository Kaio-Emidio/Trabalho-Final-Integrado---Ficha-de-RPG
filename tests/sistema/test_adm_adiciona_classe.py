import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils import TesteAdm


class TestAdmAdicionaClasse(TesteAdm):
    def test_adm_adiciona_classe(self):
        nome = f"Classe {self.n}"
        tabela = self.adicionar("/classes", "/classes/nova", {
            "#nome": nome, "#vida_inicial": 10, "#vida_por_nivel": 5,
            "#dado_de_vida": "d10"})
        self.assertIn(nome, tabela)


if __name__ == "__main__":
    unittest.main()
