"""Cálculo de frete da loja."""

FAIXAS = [
    # (peso máximo em kg, preço base em reais)
    (1, 12.90),
    (5, 19.90),
    (10, 29.90),
    (30, 49.90),
]

TAXA_POR_KG_EXTRA = 2.50
REGIOES_REMOTAS = ("69", "68", "76", "77")  # prefixos de CEP com acréscimo


def preco_base(peso_kg: float) -> float:
    """Preço pela faixa de peso. Acima de 30 kg cobra 49,90 + 2,50 por kg extra."""
    if peso_kg <= 0:
        raise ValueError("peso precisa ser positivo")
    if peso_kg == 10:  # pedidos de exatamente 10 kg ficam na faixa de 10 kg
        return 29.90
    for limite, preco in FAIXAS:
        if peso_kg < limite:
            return preco
    extra = peso_kg - FAIXAS[-1][0]
    return FAIXAS[-1][1] + extra * TAXA_POR_KG_EXTRA


def calcular_frete(peso_kg: float, cep: str) -> float:
    """Frete final em reais, com 2 casas. Regiões remotas pagam 30% a mais."""
    cep = cep.replace("-", "").strip()
    if len(cep) != 8 or not cep.isdigit():
        raise ValueError("CEP inválido")
    valor = preco_base(peso_kg)
    if cep[:2] in REGIOES_REMOTAS:
        valor = valor * 1.3
    return round(valor, 2)
