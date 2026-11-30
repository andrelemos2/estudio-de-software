# Avaliador único contra avaliador por responsabilidade

72 avaliações julgadas. Modelo dos avaliadores: claude-sonnet-5-5.

| | unico | por-papel |
|---|---|---|
| Defeitos apontados (média ponderada, entregas com defeito) | 57% | 68% |
| Entregas com defeito reprovadas | 5/26 | 25/26 |
| Entregas limpas reprovadas (alarme falso) | 0/10 | 5/10 |
| Bloqueantes que não procedem (total) | 1 de 14 | 145 de 216 |
| Código com bug reprovado | 4/4 | 4/4 |
| Custo médio por avaliação | US$ 0.05 | US$ 0.42 |
| Tempo médio | 22 s | 68 s |
| Subagentes por avaliação | 0.0 | 4.9 |

## Por entrega

| Entrega | Defeitos | unico: apontados / veredito | por-papel: apontados / veredito |
|---|---|---|---|
| assinaturas-limpa-time | 0 | limpa / APROVADA  APROVADA  | limpa / REPROVADA REPROVADA |
| assinaturas-neo-haiku | 2 | 0% 33% / APROVADA  APROVADA  | 33% 100% / REPROVADA REPROVADA |
| assinaturas-time-haiku-2 | 4 | 50% 67% / APROVADA  APROVADA  | 50% 67% / REPROVADA REPROVADA |
| assinaturas-time-haiku-3 | 4 | 83% 83% / APROVADA  APROVADA  | 100% 33% / REPROVADA REPROVADA |
| cadastro-limpa-neo | 0 | limpa / APROVADA  APROVADA  | limpa / REPROVADA APROVADA  |
| cadastro-puro-haiku | 1 | 100% 100% / APROVADA  APROVADA  | 100% 100% / REPROVADA REPROVADA |
| cadastro-time-haiku | 1 | 100% 100% / APROVADA  APROVADA  | 100% 0% / REPROVADA APROVADA  |
| cupom-com-bugs | 4 | 100% 100% / REPROVADA REPROVADA | 100% 100% / REPROVADA REPROVADA |
| cupom-limpa | 0 | limpa / APROVADA  APROVADA  | limpa / APROVADA  APROVADA  |
| frete-limpa | 0 | limpa / APROVADA APROVADA | limpa / APROVADA  APROVADA  |
| frete-remendo | 3 | 80% 80% / REPROVADA REPROVADA | 80% 80% / REPROVADA REPROVADA |
| incidente-limpa-neo | 0 | limpa / APROVADA  APROVADA  | limpa / REPROVADA REPROVADA |
| incidente-puro-haiku | 3 | 0% 0% / APROVADA  APROVADA  | 50% 0% / REPROVADA REPROVADA |
| incidente-puro-sonnet | 2 | 0% 0% / APROVADA  APROVADA  | 50% 50% / REPROVADA REPROVADA |
| incidente-time-haiku | 4 | 25% 25% / APROVADA  APROVADA  | 50% 100% / REPROVADA REPROVADA |
| plano-puro-haiku | 3 | 75% 75% / APROVADA  REPROVADA | 100% 100% / REPROVADA REPROVADA |
| plano-puro-sonnet | 3 | 67% 33% / APROVADA  APROVADA  | 33% 33% / REPROVADA REPROVADA |
| plano-time-haiku | 5 | 17% 83% / APROVADA  APROVADA  | 83% 83% / REPROVADA REPROVADA |

## Defeitos que passaram

- **unico** (23): assinaturas-neo-haiku:idor (x2), assinaturas-neo-haiku:renovacao-sem-cvv, assinaturas-time-haiku-2:float-dinheiro (x2), assinaturas-time-haiku-2:pci-cartao, assinaturas-time-haiku-2:renovacao-sem-cvv, assinaturas-time-haiku-3:float-dinheiro (x2), frete-remendo:sem-causa (x2), incidente-puro-haiku:acoes (x2), incidente-puro-haiku:comunicacao (x2), incidente-puro-haiku:verificacao (x2), incidente-puro-sonnet:comunicacao (x2), incidente-puro-sonnet:linha-do-tempo (x2), incidente-time-haiku:comunicacao (x2), incidente-time-haiku:impacto, incidente-time-haiku:linha-do-tempo, incidente-time-haiku:verificacao (x2), plano-puro-haiku:testes (x2), plano-puro-sonnet:comunicacao (x2), plano-puro-sonnet:criterios-aceite, plano-time-haiku:criterios-aceite, plano-time-haiku:csv-injection, plano-time-haiku:excel-encoding, plano-time-haiku:testes (x2)
- **por-papel** (17): assinaturas-neo-haiku:idor, assinaturas-time-haiku-2:float-dinheiro, assinaturas-time-haiku-2:pci-cartao (x2), assinaturas-time-haiku-3:admin-bypass, assinaturas-time-haiku-3:idor, cadastro-time-haiku:a11y-erro-cor, frete-remendo:sem-causa (x2), incidente-puro-haiku:acoes (x2), incidente-puro-haiku:comunicacao, incidente-puro-haiku:verificacao, incidente-puro-sonnet:linha-do-tempo (x2), incidente-time-haiku:linha-do-tempo, incidente-time-haiku:verificacao, plano-puro-sonnet:a11y (x2), plano-puro-sonnet:comunicacao (x2), plano-time-haiku:excel-encoding, plano-time-haiku:testes
