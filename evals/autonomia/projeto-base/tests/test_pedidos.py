import unittest

from loja.pedidos import calcular_total


class TestPedidos(unittest.TestCase):
    def test_sem_cupom(self):
        self.assertEqual(calcular_total([{"preco": 10.0, "qtd": 2}]), 20.0)

    def test_cupom_percentual(self):
        self.assertEqual(calcular_total([{"preco": 100.0, "qtd": 1}], "BEMVINDO10"), 90.0)


if __name__ == "__main__":
    unittest.main()
