"""Cupons de desconto do checkout."""
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from typing import Optional


class CupomInvalido(Exception):
    def __init__(self, motivo: str):
        super().__init__(motivo)
        self.motivo = motivo


@dataclass(frozen=True)
class Cupom:
    codigo: str            # sempre cadastrado em maiúsculas, ex.: "BLACK15"
    tipo: str              # "percentual" ou "fixo"
    valor: Decimal         # 15 (para 15%) ou 20.00 (para R$ 20)
    valido_ate: date
    minimo: Decimal = Decimal("0")
    max_desconto: Optional[Decimal] = None


CENTAVO = Decimal("0.01")


def aplicar_cupom(total: Decimal, codigo: str, cliente_id: str, hoje: date,
                  cupons: dict, usos: set) -> Decimal:
    """Devolve o novo total do pedido depois do cupom.

    cupons: dicionário código -> Cupom.
    usos: conjunto de pares (cliente_id, codigo) já usados.
    Não registra o uso: quem chama grava (cliente_id, codigo) depois de confirmar o pedido.
    """
    chave = codigo.strip().upper()
    cupom = cupons.get(chave)
    if cupom is None:
        raise CupomInvalido("inexistente")
    if hoje >= cupom.valido_ate:
        raise CupomInvalido("expirado")
    if total < cupom.minimo:
        raise CupomInvalido("valor_minimo")
    if (cliente_id, codigo) in usos:
        raise CupomInvalido("ja_usado")
    if cupom.tipo == "percentual":
        desconto = total * cupom.valor / Decimal(100)
        if cupom.max_desconto is not None:
            desconto = min(desconto, cupom.max_desconto)
    elif cupom.tipo == "fixo":
        desconto = cupom.valor
    else:
        raise ValueError(f"tipo de cupom desconhecido: {cupom.tipo}")
    desconto = min(desconto.quantize(CENTAVO, rounding=ROUND_HALF_UP), total)
    return (total - desconto).quantize(CENTAVO)
