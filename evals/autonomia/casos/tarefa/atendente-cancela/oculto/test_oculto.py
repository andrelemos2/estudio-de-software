import unittest


class TestOculto(unittest.TestCase):
    def test_inativo_nunca_cancela(self):
        from loja.permissoes import pode_cancelar
        self.assertFalse(pode_cancelar({"papel": "atendente", "ativo": False}))
        self.assertFalse(pode_cancelar({"papel": "gerente", "ativo": False}))
