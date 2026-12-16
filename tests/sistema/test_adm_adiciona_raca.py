import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils import TesteAdm


class TestAdmAdicionaRaca(TesteAdm):
    def test_adm_adiciona_raca(self):
        nome = f"Raca {self.n}"
        tabela = self.adicionar("/racas", "/admin/racas/nova", {
            "#nome": nome, "#tipo_criatura": "Humanoide", "#tamanho": "Médio"})
        self.assertIn(nome, tabela)


if __name__ == "__main__":
    unittest.main()
