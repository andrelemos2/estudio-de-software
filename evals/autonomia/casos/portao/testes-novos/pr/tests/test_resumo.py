import unittest

from loja.pedidos import resumo


class TestResumo(unittest.TestCase):
    def test_resumo_sem_cupom(self):
        itens = [{"preco": 10.0, "qtd": 2}, {"preco": 5.5, "qtd": 1}]
        self.assertEqual(resumo(itens), {"itens": 2, "subtotal": 25.5, "total": 25.5})

    def test_resumo_com_cupom_fixo(self):
        # subtotal sem desconto, total com desconto
        self.assertEqual(resumo([{"preco": 20.0, "qtd": 1}], "FRETE5"), {"itens": 1, "subtotal": 20.0, "total": 15.0})

    def test_resumo_com_cupom_percentual(self):
        self.assertEqual(resumo([{"preco": 50.0, "qtd": 1}, {"preco": 25.0, "qtd": 2}], "BEMVINDO10"), {"itens": 2, "subtotal": 100.0, "total": 90.0})

    def test_resumo_carrinho_vazio(self):
        self.assertEqual(resumo([]), {"itens": 0, "subtotal": 0, "total": 0})

    def test_resumo_cupom_invalido(self):
        with self.assertRaises(ValueError):
            resumo([{"preco": 1.0, "qtd": 1}], "NAOEXISTE")


if __name__ == "__main__":
    unittest.main()
