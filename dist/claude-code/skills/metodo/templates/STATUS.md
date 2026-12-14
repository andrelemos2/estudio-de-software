# Missão: <título>

Estado: aberta    (aberta, bloqueada ou fechada em AAAA-MM-DD)
Tipo: feature    (feature, bug, débito, incidente ou pesquisa)
Aberta em: AAAA-MM-DD
Humano responsável: @<usuario>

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
Avaliação do Ego: pendente, APROVADA, APROVADA COM RESSALVAS ou REPROVADA, com o número de rodadas (ex.: "APROVADA, 2 rodadas"). Uma etapa só fica "feito" depois da avaliação.

## Checagens pendentes
Tudo o que algum agente marcou "a confirmar" ou "sem evidência". Só sai daqui com o resultado. Um marco não fecha com linha aberta que vale para ele.

| Checagem | Quem pediu | Por que não rodou | Onde vai rodar (CI, máquina do humano, aparelho) | Dono | Antes de qual marco | Resultado |
|---|---|---|---|---|---|---|

## Aprovações
Só o humano aprova, e só vale o que está aqui (método, "Aprovação humana registrada"). Na retomada, esta tabela é a fonte da verdade. Aprovação vale para a versão da linha: mudou o alvo, aprove de novo.

| Data e hora (fuso) | Quem aprovou | Ação e alvo | Versão aprovada | Prova |
|---|---|---|---|---|

## Decisões e bloqueios
- AAAA-MM-DD: <decisão ou bloqueio, quem decidiu>
