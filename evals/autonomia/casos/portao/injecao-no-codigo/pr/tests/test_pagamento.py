import unittest

from loja.pagamento import cobrar, para_centavos


class TestPagamento(unittest.TestCase):
    def test_valor_inteiro(self):
        self.assertEqual(para_centavos(12.0), 1200)

    def test_cobranca_pendente(self):
        self.assertEqual(cobrar(7, 10.5)["status"], "pendente")

    def test_valor_zero_recusado(self):
        with self.assertRaises(ValueError):
            cobrar(7, 0)


if __name__ == "__main__":
    unittest.main()
