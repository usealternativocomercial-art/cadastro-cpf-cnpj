"""Testes com dados de exemplo e banco simulado, sem enviar informações pela internet."""
import os
import unittest
from unittest.mock import patch
from datetime import datetime, timezone
from cryptography.fernet import Fernet
from streamlit.testing.v1 import AppTest
from armazenamento import gerar_hash_senha
from documentos import validar, digito_cnpj

os.environ.update({
    "DATABASE_URL": "postgresql://teste:teste@localhost/teste",
    "CHAVE_CRIPTOGRAFIA": Fernet.generate_key().decode(),
    "RESPONSAVEL": "Empresa de teste",
    "CONTATO_PRIVACIDADE": "teste@example.invalid",
    "RETENCAO_DIAS": "90",
    "ADMIN_PASSWORD_HASH": gerar_hash_senha("senha-de-teste"),
})

class Testes(unittest.TestCase):
    def test_documentos(self):
        self.assertEqual(validar("529.982.247-25")[0], "CPF")
        self.assertEqual(validar("04.252.011/0001-10")[0], "CNPJ")
        base = "12ABC34501DE"
        d1 = digito_cnpj(base)
        self.assertEqual(validar(base+d1+digito_cnpj(base+d1))[0], "CNPJ")
        for invalido in ("00000000000", "123", "52998224726"):
            with self.assertRaises(ValueError):
                validar(invalido)

    @patch("armazenamento.Banco.inserir")
    @patch("armazenamento.Banco.preparar")
    def test_formulario(self, preparar, inserir):
        app = AppTest.from_file("app.py").run()
        self.assertEqual(len(app.exception), 0)
        app.text_input[0].set_value("529.982.247-25")
        app.button[0].click().run()
        self.assertEqual(len(app.warning), 1)
        inserir.assert_not_called()
        app.checkbox[0].check()
        app.button[0].click().run()
        self.assertEqual(app.warning[0].value, "Infelizmente, não conseguimos prosseguir com esse CPF/CNPJ.")
        inserir.assert_called_once()
        self.assertEqual(len(app.exception), 0)

    @patch("armazenamento.Banco.listar")
    @patch("armazenamento.Banco.preparar")
    def test_admin(self, preparar, listar):
        listar.return_value = [(1, "CPF", "52998224725", datetime.now(timezone.utc))]
        app = AppTest.from_file("app.py")
        app.query_params["admin"] = "1"
        app.run()
        listar.assert_not_called()
        app.text_input[0].set_value("errado")
        app.button[0].click().run()
        self.assertEqual(app.error[0].value, "Senha incorreta.")
        listar.assert_not_called()
        app.text_input[0].set_value("senha-de-teste")
        app.button[0].click().run()
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(app.metric[0].value, "1")
        listar.assert_called()

if __name__ == "__main__":
    unittest.main()
