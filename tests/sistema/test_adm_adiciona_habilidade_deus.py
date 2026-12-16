import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils import TesteAdm


class TestAdmAdicionaHabilidadeDeus(TesteAdm):
    def test_adm_adiciona_habilidade_de_deus(self):
        nome = f"Bênção {self.n}"
        tabela = self.adicionar("/habilidades-deus", "/admin/habilidades-deus/novo", {
            "#deus": f"Deus {self.n}", "#nome": nome, "#nivel": 2,
            "#descricao": "Descrição de teste"})
        self.assertIn(nome, tabela)


if __name__ == "__main__":
    unittest.main()
