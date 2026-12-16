import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils import TesteAdm


class TestAdmAdicionaHabilidadeRaca(TesteAdm):
    def test_adm_adiciona_habilidade_de_raca(self):
        # A habilidade precisa de uma raça: cria uma antes.
        raca = f"Raca {self.n}"
        self.adicionar("/racas", "/admin/racas/nova", {
            "#nome": raca, "#tipo_criatura": "Humanoide", "#tamanho": "Médio"})

        nome = f"Habilidade {self.n}"
        tabela = self.adicionar(
            "/wiki/habilidades-raca", "/admin/habilidades-raca/nova",
            {"#nome": nome, "#descricao": "Descrição de teste"},
            {"#id_raca": raca})
        self.assertIn(nome, tabela)


if __name__ == "__main__":
    unittest.main()
