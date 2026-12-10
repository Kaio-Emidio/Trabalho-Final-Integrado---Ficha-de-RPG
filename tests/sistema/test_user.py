from random import randint
import unittest
from playwright.sync_api import sync_playwright

class TestMenuInserir(unittest.TestCase):
    def test_inserir_usuario(self):
        with sync_playwright() as playwright:
            navegador = playwright.chromium.launch(
                headless=False,
                slow_mo=1500)
            pagina = navegador.new_page()
