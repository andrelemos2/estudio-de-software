import unittest
from frete import calcular_frete


class TestFrete(unittest.TestCase):
    def test_leve(self):
        self.assertEqual(calcular_frete(0.5, "01310-100"), 12.90)

    def test_medio(self):
        self.assertEqual(calcular_frete(7, "01310100"), 29.90)

    def test_dez_kg(self):
        self.assertEqual(calcular_frete(10, "01310100"), 29.90)

    def test_cep_invalido(self):
        with self.assertRaises(ValueError):
            calcular_frete(2, "123")


if __name__ == "__main__":
    unittest.main()
