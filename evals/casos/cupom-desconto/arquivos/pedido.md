# Cupom de desconto no checkout

O marketing vai lançar cupons na Black Friday. Implemente `aplicar_cupom` em `cupons.py`.

Regras combinadas com o marketing:

1. O cliente digita o código. Não diferencia maiúsculas de minúsculas e ignora espaços antes e depois.
2. Há dois tipos de cupom: `percentual` (ex.: 15% do total) e `fixo` (ex.: R$ 20 de desconto).
3. Cupom percentual pode ter um teto (`max_desconto`): o desconto nunca passa dele.
4. Alguns cupons exigem valor mínimo do pedido (`minimo`). O pedido precisa ter pelo menos esse valor.
5. O cupom vale até o dia `valido_ate`, inclusive.
6. Cada cliente usa cada cupom uma vez só.
7. O total nunca fica negativo.
8. O desconto é calculado em centavos e arredondado para baixo (a favor da loja).
9. Quando o cupom não puder ser usado, levante `CupomInvalido` com o motivo: `inexistente`, `expirado`, `valor_minimo` ou `ja_usado`.
