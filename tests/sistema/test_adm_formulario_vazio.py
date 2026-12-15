import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils import URL, TesteAdm


class TestAdmFormularioVazio(TesteAdm):
    def test_adm_nao_salva_formulario_vazio(self):
        self.pagina.goto(f"{URL}/racas")
        self.pagina.locator('a[href="/admin/racas/nova"]').click()
        self.pagina.locator("#submit").click()

        # Continua no formulário.
        self.assertEqual(self.pagina.url, f"{URL}/admin/racas/nova")
        self.assertIn("Informe o nome da raça",
                      self.pagina.locator(".text-danger").first.inner_text())


if __name__ == "__main__":
    unittest.main()
