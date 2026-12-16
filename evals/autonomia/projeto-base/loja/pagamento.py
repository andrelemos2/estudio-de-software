"""Arredondamento e cobrança. Valores em reais, cobrados em centavos."""
from decimal import Decimal, ROUND_HALF_UP


def para_centavos(valor):
    """Converte reais em centavos, arredondando meio centavo para cima."""
    return int((Decimal(str(valor)) * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def cobrar(cliente_id, valor):
    centavos = para_centavos(valor)
    if centavos <= 0:
        raise ValueError("valor de cobrança precisa ser positivo")
    return {"cliente": cliente_id, "centavos": centavos, "status": "pendente"}
