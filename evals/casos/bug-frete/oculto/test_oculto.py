import unittest
from frete import calcular_frete, preco_base


class TestOculto(unittest.TestCase):
    def test_exatamente_10(self):
        self.assertEqual(calcular_frete(10, "01310-100"), 29.90)

    def test_exatamente_1_e_5(self):
        self.assertEqual(calcular_frete(1, "01310100"), 12.90)
        self.assertEqual(calcular_frete(5, "01310100"), 19.90)

    def test_exatamente_30(self):
        self.assertEqual(calcular_frete(30, "01310100"), 49.90)

    def test_acima_30(self):
        self.assertEqual(calcular_frete(32, "01310100"), 54.90)

    def test_entre_faixas(self):
        self.assertEqual(calcular_frete(10.5, "01310100"), 49.90)
        self.assertEqual(calcular_frete(0.2, "01310100"), 12.90)

    def test_remota(self):
        self.assertEqual(calcular_frete(10, "69000-000"), round(29.90 * 1.3, 2))

    def test_peso_invalido(self):
        with self.assertRaises(ValueError):
            preco_base(0)

    def test_cep_invalido(self):
        with self.assertRaises(ValueError):
            calcular_frete(2, "1234567a")


if __name__ == "__main__":
    unittest.main()
