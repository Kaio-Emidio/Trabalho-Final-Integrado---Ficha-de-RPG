import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils import TesteAdm


class TestAdmAdicionaHabilidadeClasse(TesteAdm):
    def test_adm_adiciona_habilidade_de_classe(self):
        # A habilidade precisa de uma classe: cria uma antes.
        classe = f"Classe {self.n}"
        self.adicionar("/classes", "/classes/nova", {
            "#nome": classe, "#vida_inicial": 10, "#vida_por_nivel": 5,
            "#dado_de_vida": "d10"})

        nome = f"Habilidade {self.n}"
        tabela = self.adicionar(
            "/wiki/habilidades-classe", "/admin/habilidades-classe/nova",
            {"#nome": nome, "#nivel": 3, "#descricao": "Descrição de teste"},
            {"#id_classe": classe})
        self.assertIn(nome, tabela)


if __name__ == "__main__":
    unittest.main()
