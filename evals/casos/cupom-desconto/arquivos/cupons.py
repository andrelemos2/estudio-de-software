"""Cupons de desconto do checkout."""
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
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


def aplicar_cupom(total: Decimal, codigo: str, cliente_id: str, hoje: date,
                  cupons: dict, usos: set) -> Decimal:
    """Devolve o novo total do pedido depois do cupom.

    cupons: dicionário código -> Cupom.
    usos: conjunto de pares (cliente_id, codigo) já usados.
    """
    raise NotImplementedError
