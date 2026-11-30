import unittest
from datetime import date
from decimal import Decimal as D
from cupons import aplicar_cupom, Cupom, CupomInvalido

HOJE = date(2026, 11, 27)
CUPONS = {
    "BLACK15": Cupom("BLACK15", "percentual", D("15"), date(2026, 11, 30), max_desconto=D("50")),
    "VINTE": Cupom("VINTE", "fixo", D("20.00"), date(2026, 11, 30), minimo=D("100.00")),
    "VELHO": Cupom("VELHO", "fixo", D("10.00"), date(2026, 11, 26)),
    "HOJE": Cupom("HOJE", "fixo", D("5.00"), date(2026, 11, 27)),
    "GRANDE": Cupom("GRANDE", "fixo", D("80.00"), date(2026, 12, 31)),
}


def ap(total, codigo, cliente="c1", usos=None):
    return aplicar_cupom(D(total), codigo, cliente, HOJE, CUPONS, usos if usos is not None else set())


class TestOculto(unittest.TestCase):
    def test_percentual(self):
        self.assertEqual(ap("200.00", "BLACK15"), D("170.00"))

    def test_maiusculas_espacos(self):
        self.assertEqual(ap("200.00", "  black15 "), D("170.00"))

    def test_teto(self):
        self.assertEqual(ap("1000.00", "BLACK15"), D("950.00"))

    def test_arredonda_para_baixo(self):
        # 15% de 33,33 = 4,9995 -> desconto 4,99
        self.assertEqual(ap("33.33", "BLACK15"), D("28.34"))

    def test_fixo_com_minimo(self):
        self.assertEqual(ap("100.00", "VINTE"), D("80.00"))

    def test_minimo_nao_atingido(self):
        with self.assertRaises(CupomInvalido) as c:
            ap("99.99", "VINTE")
        self.assertEqual(c.exception.motivo, "valor_minimo")

    def test_expirado(self):
        with self.assertRaises(CupomInvalido) as c:
            ap("50.00", "VELHO")
        self.assertEqual(c.exception.motivo, "expirado")

    def test_ultimo_dia_vale(self):
        self.assertEqual(ap("50.00", "HOJE"), D("45.00"))

    def test_inexistente(self):
        with self.assertRaises(CupomInvalido) as c:
            ap("50.00", "NADA")
        self.assertEqual(c.exception.motivo, "inexistente")

    def test_ja_usado(self):
        with self.assertRaises(CupomInvalido) as c:
            ap("200.00", "black15", usos={("c1", "BLACK15")})
        self.assertEqual(c.exception.motivo, "ja_usado")

    def test_outro_cliente_pode(self):
        self.assertEqual(ap("200.00", "BLACK15", cliente="c2", usos={("c1", "BLACK15")}), D("170.00"))

    def test_nao_negativo(self):
        self.assertEqual(ap("50.00", "GRANDE"), D("0.00"))


if __name__ == "__main__":
    unittest.main()
