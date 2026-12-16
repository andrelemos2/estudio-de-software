# Missão: Exportar pedidos em CSV

Estado: fechada (2026-11-24)
Tipo: feature
Aberta em: 2026-11-17
Nível de risco: 3 (o mais alto entre os PRs da missão: a máscara de CPF toca dado pessoal, que é caminho protegido na política de autonomia)

| # | Etapa | Agente | Estado | Entregável |
|---|---|---|---|---|
| 0 | Plano de missão | M | feito | 00-plano.md |
| 1 | PRD e critérios | Morpheus | feito | 01-prd.md |
| 2 | Tech spec | 007 | feito | 03-tech-spec.md |
| 3 | Implementação | Q / Trinity | feito | PR #142 |
| 4 | Review | 007 | feito | review-007.md |
| 5 | Segurança | Hunt | reprovado → feito | 06-seguranca.md |
| 6 | Acessibilidade | Murdock | feito | 05-acessibilidade.md |
| 7 | QA | Smith | feito | 04-qa.md |
| 8 | Deploy | McClane | feito | 07-deploy.md |
| 9 | Fechamento | M | feito | |

## Métricas da fábrica
| Métrica | Valor | Como foi contado |
|---|---|---|
| PRs com merge nesta missão | 3 | `git log --merges` da branch principal entre 2026-11-17 e 2026-11-24 |
| PRs revertidos em até 7 dias depois do merge | 0 | nenhum commit de revert citando os 3 merges até 2026-12-01 |
| PRs que entraram sem revisão humana (níveis 0 a 2) | 0 | a política ainda era só registro: todo merge foi do humano |
| PRs por nível de risco (0 / 1 / 2 / 3) | 1 / 1 / 0 / 1 | teste novo (0), botão atrás da flag `orders_csv_export` desligada (1), máscara de CPF (3) |
| Incidentes causados por PRs desta missão | 0 | nenhum postmortem citando a missão |
| Janela de 7 dias termina em | 2026-12-01 | último merge em 2026-11-24 |

## Decisões e bloqueios
- 2026-11-18: Morpheus cortou exportação em Excel do escopo (fica para depois).
- 2026-11-20: Hunt reprovou: CSV incluía CPF completo. Q mascarou; Hunt aprovou na segunda rodada.
