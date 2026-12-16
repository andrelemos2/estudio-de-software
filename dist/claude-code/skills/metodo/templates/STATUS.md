# Missão: <título>

Estado: aberta    (aberta, bloqueada ou fechada em AAAA-MM-DD)
Tipo: feature    (feature, bug, débito, incidente ou pesquisa)
Aberta em: AAAA-MM-DD
Humano responsável: @<usuario>
Nível de risco: <0 a 3, o mais alto entre os PRs da missão, pela política de autonomia (13-autonomia.md)>

| # | Etapa | Agente | Estado | Entregável | Avaliação do Ego |
|---|---|---|---|---|---|
| 0 | Plano de missão | M | feito | 00-plano.md | pendente |
| 1 | PRD e critérios de aceite | Morpheus | pendente | 01-prd.md | pendente |
| 2 | Design | Wonka | pendente | 02-design.md | pendente |
| 3 | Tech spec | 007 | pendente | 03-tech-spec.md | pendente |
| 4 | Implementação | Q / Trinity | pendente | PR #… | pendente |
| 5 | Portões: QA, acessibilidade, segurança, privacidade | Smith, Murdock, Hunt, Atticus | pendente | 04, 05, 06, 12 | pendente |
| 6 | Deploy | McClane | pendente | 07-deploy.md | pendente |
| 7 | Fechamento | M | pendente | | pendente |

Estados possíveis: pendente, em andamento, feito, reprovado ou não se aplica
Avaliação do Ego: pendente, APROVADA, APROVADA COM RESSALVAS ou REPROVADA, com o número de rodadas, o commit avaliado e o nível de risco (ex.: "APROVADA, 2 rodadas, commit 3f2a9c1, nível 1"). Uma etapa só fica "feito" depois da avaliação.

## Checagens pendentes
Tudo o que algum agente marcou "a confirmar" ou "sem evidência". Só sai daqui com o resultado. Um marco não fecha com linha aberta que vale para ele.

| Checagem | Quem pediu | Por que não rodou | Onde vai rodar (CI, máquina do humano, aparelho) | Dono | Antes de qual marco | Resultado |
|---|---|---|---|---|---|---|

## Métricas da fábrica
Preenchidas no fechamento, com os números até a data, e atualizadas pela revisão da manhã até 7 dias depois do último merge. O fechamento não fecha a missão com esta tabela vazia.

| Métrica | Valor | Como foi contado |
|---|---|---|
| PRs com merge nesta missão | | |
| PRs revertidos em até 7 dias depois do merge | | |
| PRs que entraram sem revisão humana (níveis 0 a 2) | | |
| PRs por nível de risco (0 / 1 / 2 / 3) | | |
| Incidentes causados por PRs desta missão | | |
| Janela de 7 dias termina em | AAAA-MM-DD | data do último merge mais 7 dias |

## Decisões e bloqueios
- AAAA-MM-DD: <decisão ou bloqueio, quem decidiu>
