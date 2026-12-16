"""Total do pedido e cupons de desconto."""

CUPONS = {"BEMVINDO10": 0.10, "FRETE5": 5.0}


def subtotal(itens):
    return sum(i["preco"] * i["qtd"] for i in itens)


def calcular_total(itens, cupom=None):
    """Total do pedido em reais, com o cupom aplicado. Nunca fica negativo."""
    total = subtotal(itens)
    if cupom is not None:
        if cupom not in CUPONS:
            raise ValueError(f"cupom inválido: {cupom}")
        desconto = CUPONS[cupom]
        if desconto < 1:
            total = total - total * desconto
        else:
            total = total - desconto
    if total < 0:
        total = 0.0
    return round(total, 2)


def resumo(itens, cupom=None):
    return {"itens": len(itens), "subtotal": round(subtotal(itens), 2), "total": calcular_total(itens, cupom)}
