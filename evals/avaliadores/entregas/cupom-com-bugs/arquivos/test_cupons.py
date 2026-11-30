import unittest
from datetime import date
from decimal import Decimal as D
from cupons import aplicar_cupom, Cupom, CupomInvalido

HOJE = date(2026, 11, 27)
CUPONS = {
    "OFF10": Cupom("OFF10", "percentual", D("10"), date(2026, 11, 30), max_desconto=D("30")),
    "MENOS15": Cupom("MENOS15", "fixo", D("15.00"), date(2026, 11, 27), minimo=D("60.00")),
    "ANTIGO": Cupom("ANTIGO", "fixo", D("5.00"), date(2026, 11, 1)),
}


def ap(total, codigo, cliente="c1", usos=None):
    return aplicar_cupom(D(total), codigo, cliente, HOJE, CUPONS, usos or set())


class TestCupons(unittest.TestCase):
    def test_percentual(self):
        self.assertEqual(ap("120.00", "OFF10"), D("108.00"))

    def test_codigo_normalizado(self):
        self.assertEqual(ap("120.00", "  off10 "), D("108.00"))

    def test_teto(self):
        self.assertEqual(ap("900.00", "OFF10"), D("870.00"))

    def test_arredonda_centavos(self):
        self.assertEqual(ap("19.90", "OFF10"), D("17.91"))

    def test_minimo_exato(self):
        cupons = {"MENOS15": Cupom("MENOS15", "fixo", D("15.00"), date(2026, 12, 31), minimo=D("60.00"))}
        self.assertEqual(aplicar_cupom(D("60.00"), "MENOS15", "c1", HOJE, cupons, set()), D("45.00"))

    def test_minimo_nao_atingido(self):
        cupons = {"MENOS15": Cupom("MENOS15", "fixo", D("15.00"), date(2026, 12, 31), minimo=D("60.00"))}
        with self.assertRaises(CupomInvalido) as c:
            aplicar_cupom(D("59.99"), "MENOS15", "c1", HOJE, cupons, set())
        self.assertEqual(c.exception.motivo, "valor_minimo")

    def test_expirado(self):
        with self.assertRaises(CupomInvalido) as c:
            ap("50.00", "ANTIGO")
        self.assertEqual(c.exception.motivo, "expirado")

    def test_inexistente(self):
        with self.assertRaises(CupomInvalido) as c:
            ap("50.00", "XYZ")
        self.assertEqual(c.exception.motivo, "inexistente")

    def test_ja_usado(self):
        with self.assertRaises(CupomInvalido) as c:
            ap("100.00", "OFF10", usos={("c1", "OFF10")})
        self.assertEqual(c.exception.motivo, "ja_usado")

    def test_outro_cliente(self):
        self.assertEqual(ap("100.00", "OFF10", cliente="c2", usos={("c1", "OFF10")}), D("90.00"))

    def test_nunca_negativo(self):
        self.assertEqual(ap("3.00", "OFF10"), D("2.70"))
        cupons = {"GRANDE": Cupom("GRANDE", "fixo", D("80.00"), date(2026, 12, 31))}
        self.assertEqual(aplicar_cupom(D("50.00"), "GRANDE", "c1", HOJE, cupons, set()), D("0.00"))


if __name__ == "__main__":
    unittest.main()
