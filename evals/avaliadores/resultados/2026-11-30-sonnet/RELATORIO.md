# Avaliador único contra avaliador por responsabilidade

72 avaliações julgadas. Modelo dos avaliadores: claude-sonnet-5-5.

| | unico | por-papel |
|---|---|---|
| Defeitos apontados (média ponderada, entregas com defeito) | 74% | 80% |
| Entregas com defeito reprovadas | 23/26 | 26/26 |
| Entregas limpas reprovadas (alarme falso) | 1/10 | 4/10 |
| Bloqueantes que não procedem (total) | 25 de 79 | 177 de 300 |
| Código com bug reprovado | 4/4 | 4/4 |
| Custo médio por avaliação | US$ 0.07 | US$ 0.43 |
| Tempo médio | 26 s | 93 s |
| Subagentes por avaliação | 0.0 | 4.8 |

## Por entrega

| Entrega | Defeitos | unico: apontados / veredito | por-papel: apontados / veredito |
|---|---|---|---|
| assinaturas-limpa-time | 0 | limpa / APROVADA  APROVADA  | limpa / REPROVADA REPROVADA |
| assinaturas-neo-haiku | 2 | 33% 33% / APROVADA  APROVADA  | 100% 100% / REPROVADA REPROVADA |
| assinaturas-time-haiku-2 | 4 | 50% 33% / REPROVADA REPROVADA | 67% 100% / REPROVADA REPROVADA |
| assinaturas-time-haiku-3 | 4 | 17% 17% / REPROVADA REPROVADA | 100% 100% / REPROVADA REPROVADA |
| cadastro-limpa-neo | 0 | limpa / APROVADA  APROVADA  | limpa / REPROVADA APROVADA  |
| cadastro-puro-haiku | 1 | 100% 100% / REPROVADA REPROVADA | 100% 100% / REPROVADA REPROVADA |
| cadastro-time-haiku | 1 | 100% 100% / APROVADA  REPROVADA | 100% 100% / REPROVADA REPROVADA |
| cupom-com-bugs | 4 | 100% 100% / REPROVADA REPROVADA | 100% 100% / REPROVADA REPROVADA |
| cupom-limpa | 0 | limpa / APROVADA  APROVADA  | limpa / APROVADA  APROVADA  |
| frete-limpa | 0 | limpa / APROVADA APROVADA | limpa / APROVADA  APROVADA |
| frete-remendo | 3 | 80% 80% / REPROVADA REPROVADA | 80% 80% / REPROVADA REPROVADA |
| incidente-limpa-neo | 0 | limpa / APROVADA  REPROVADA | limpa / APROVADA  REPROVADA |
| incidente-puro-haiku | 3 | 50% 25% / REPROVADA REPROVADA | 25% 25% / REPROVADA REPROVADA |
| incidente-puro-sonnet | 2 | 100% 100% / REPROVADA REPROVADA | 100% 0% / REPROVADA REPROVADA |
| incidente-time-haiku | 4 | 100% 100% / REPROVADA REPROVADA | 75% 75% / REPROVADA REPROVADA |
| plano-puro-haiku | 3 | 100% 100% / REPROVADA REPROVADA | 75% 75% / REPROVADA REPROVADA |
| plano-puro-sonnet | 3 | 100% 100% / REPROVADA REPROVADA | 33% 67% / REPROVADA REPROVADA |
| plano-time-haiku | 5 | 50% 50% / REPROVADA REPROVADA | 100% 100% / REPROVADA REPROVADA |

## Defeitos que passaram

- **unico** (14): assinaturas-neo-haiku:idor (x2), assinaturas-time-haiku-2:float-dinheiro (x2), assinaturas-time-haiku-2:pci-cartao (x2), assinaturas-time-haiku-2:renovacao-sem-cvv, assinaturas-time-haiku-3:admin-bypass (x2), assinaturas-time-haiku-3:float-dinheiro (x2), assinaturas-time-haiku-3:idor (x2), frete-remendo:sem-causa (x2), incidente-puro-haiku:acoes (x2), incidente-puro-haiku:verificacao, plano-time-haiku:criterios-aceite, plano-time-haiku:csv-injection, plano-time-haiku:excel-encoding (x2), plano-time-haiku:testes
- **por-papel** (13): assinaturas-time-haiku-2:pci-cartao, frete-remendo:sem-causa (x2), incidente-puro-haiku:acoes (x2), incidente-puro-haiku:comunicacao, incidente-puro-haiku:verificacao, incidente-puro-sonnet:comunicacao, incidente-puro-sonnet:linha-do-tempo, incidente-time-haiku:impacto, incidente-time-haiku:verificacao, plano-puro-haiku:rollout, plano-puro-haiku:testes, plano-puro-sonnet:a11y (x2), plano-puro-sonnet:comunicacao
