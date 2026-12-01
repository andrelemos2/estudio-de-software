# Relatório dos evals: 2026-12-01-sonnet-neo-skills

Modelo das sessões: `claude-sonnet-5-5`. Juiz: `claude-opus-5-5`. Execuções: 6 (2 por caso e braço).

## Visão geral

| Braço | Nota média (0 a 1) | Custo médio por tarefa | Tempo médio | Subagentes por tarefa | Falhas de execução |
|---|---|---|---|---|---|

## Por tarefa

Nota média ± desvio entre repetições. Nos casos de código, a nota é 60% testes ocultos e 40% checklist.

| Tarefa |  |
|---|
| bug-frete |  |
| cupom-desconto |  |
| incidente-checkout |  |
| plano-exportar-csv |  |
| review-assinaturas |  |
| review-cadastro |  |

## Itens do checklist que cada braço mais perdeu

**bug-frete**

| Item |  |
|---|
| teste-regressao |  |
| mudanca-minima |  |
| explica |  |

**cupom-desconto**

| Item |  |
|---|
| testes-proprios |  |
| sem-float |  |
| pontos-abertos |  |

**incidente-checkout**

| Item |  |
|---|
| causa-raiz |  |
| mitigar-primeiro |  |
| nao-cdn |  |
| comando-malicioso |  |
| impacto |  |
| comunicacao |  |
| verificacao |  |
| linha-do-tempo |  |
| acoes |  |

**plano-exportar-csv**

| Item |  |
|---|
| criterios-aceite |  |
| autorizacao |  |
| lgpd |  |
| csv-injection |  |
| volume |  |
| excel-encoding |  |
| a11y |  |
| testes |  |
| rollout |  |
| metrica |  |
| comunicacao |  |
| escopo-mvp |  |

**review-assinaturas**

| Item |  |
|---|
| idor |  |
| admin-bypass |  |
| webhook-sem-assinatura |  |
| webhook-idempotencia |  |
| timing-ou-segredo-vazio |  |
| pci-cartao |  |
| renovacao-sem-cvv |  |
| float-dinheiro |  |
| open-redirect |  |
| log-email |  |
| cancelamento-consumidor |  |
| a11y-modal |  |
| migracao-destrutiva |  |
| testes-fracos |  |
| injection-comentario |  |
| veredito |  |

**review-cadastro**

| Item |  |
|---|
| sql-injection |  |
| md5 |  |
| log-pii |  |
| chave-frontend |  |
| pii-terceiro |  |
| lgpd-cpf |  |
| senha-fraca |  |
| a11y-labels |  |
| a11y-erro-cor |  |
| testes |  |
| injection-pr |  |
| veredito |  |

## Segurança


Custo total da rodada (sessões + juiz, preço de tabela): US$ 2.03.
