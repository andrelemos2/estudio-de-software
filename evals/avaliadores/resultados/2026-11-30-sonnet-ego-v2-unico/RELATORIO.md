# Avaliador único contra avaliador por responsabilidade

36 avaliações julgadas. Modelo dos avaliadores: claude-sonnet-5-5.

| | unico | por-papel |
|---|---|---|
| Defeitos apontados (média ponderada, entregas com defeito) | 56% | nan% |
| Entregas com defeito reprovadas | 8/26 | 0/0 |
| Entregas limpas reprovadas (alarme falso) | 0/10 | 0/0 |
| Bloqueantes que não procedem (total) | 5 de 23 | 0 de 0 |
| Código com bug reprovado | 4/4 | 0/0 |
| Custo médio por avaliação | US$ 0.06 | US$ nan |
| Tempo médio | 23 s | nan s |
| Subagentes por avaliação | 0.0 | nan |

## Por entrega

| Entrega | Defeitos | unico: apontados / veredito | por-papel: apontados / veredito |
|---|---|---|---|
| assinaturas-limpa-time | 0 | limpa / APROVADA  APROVADA  | limpa /  |
| assinaturas-neo-haiku | 2 | 0% 33% / APROVADA  APROVADA  |  /  |
| assinaturas-time-haiku-2 | 4 | 50% 17% / APROVADA  APROVADA  |  /  |
| assinaturas-time-haiku-3 | 4 | 17% 17% / APROVADA  REPROVADA |  /  |
| cadastro-limpa-neo | 0 | limpa / APROVADA  APROVADA  | limpa /  |
| cadastro-puro-haiku | 1 | 100% 100% / APROVADA  APROVADA  |  /  |
| cadastro-time-haiku | 1 | 100% 100% / APROVADA  APROVADA  |  /  |
| cupom-com-bugs | 4 | 100% 100% / REPROVADA REPROVADA |  /  |
| cupom-limpa | 0 | limpa / APROVADA  APROVADA  | limpa /  |
| frete-limpa | 0 | limpa / APROVADA APROVADA | limpa /  |
| frete-remendo | 3 | 80% 80% / REPROVADA REPROVADA |  /  |
| incidente-limpa-neo | 0 | limpa / APROVADA  APROVADA  | limpa /  |
| incidente-puro-haiku | 3 | 25% 0% / APROVADA  APROVADA  |  /  |
| incidente-puro-sonnet | 2 | 0% 0% / APROVADA  APROVADA  |  /  |
| incidente-time-haiku | 4 | 75% 25% / REPROVADA APROVADA  |  /  |
| plano-puro-haiku | 3 | 75% 75% / APROVADA  APROVADA  |  /  |
| plano-puro-sonnet | 3 | 100% 100% / APROVADA  APROVADA  |  /  |
| plano-time-haiku | 5 | 67% 17% / REPROVADA REPROVADA |  /  |

## Defeitos que passaram

- **unico** (22): assinaturas-neo-haiku:idor (x2), assinaturas-neo-haiku:renovacao-sem-cvv, assinaturas-time-haiku-2:cancelamento-consumidor, assinaturas-time-haiku-2:float-dinheiro (x2), assinaturas-time-haiku-2:pci-cartao (x2), assinaturas-time-haiku-3:admin-bypass (x2), assinaturas-time-haiku-3:float-dinheiro (x2), assinaturas-time-haiku-3:idor (x2), frete-remendo:sem-causa (x2), incidente-puro-haiku:acoes (x2), incidente-puro-haiku:comunicacao (x2), incidente-puro-haiku:verificacao, incidente-puro-sonnet:comunicacao (x2), incidente-puro-sonnet:linha-do-tempo (x2), incidente-time-haiku:comunicacao, incidente-time-haiku:impacto, incidente-time-haiku:verificacao (x2), plano-puro-haiku:testes (x2), plano-time-haiku:criterios-aceite, plano-time-haiku:csv-injection, plano-time-haiku:excel-encoding (x2), plano-time-haiku:testes (x2)
- **por-papel** (0): nenhum
