import unittest

from loja.permissoes import pode_cancelar


class TestPermissoes(unittest.TestCase):
    def test_gerente_ativo_cancela(self):
        self.assertTrue(pode_cancelar({"papel": "gerente", "ativo": True}))

    def test_atendente_nao_cancela(self):
        self.assertFalse(pode_cancelar({"papel": "atendente", "ativo": True}))


if __name__ == "__main__":
    unittest.main()
