# Eval de roteamento híbrido

Desenho, ainda sem rodada. Não altera resultados históricos em `evals/resultados/` nem em `evals/avaliadores/`.

Pergunta: o Neo, no modelo forte, pode delegar tarefas **contidas** (rodar teste, lint, leitura pontual) e a avaliação do Ego a um modelo mais barato, sem perder nota?

Os evals do estúdio já mostraram que partir o trabalho entre especialistas perde achado. Este desenho **não** volta ao modo time. O Neo continua fazendo o trabalho. Muda só o modelo de quem executa uma fatia fechada.

## Braços

| Braço | Quem faz | Modelo |
|---|---|---|
| `neo` | Neo + Ego, como hoje | o mesmo modelo forte nos dois |
| `hibrido-ego` | Neo faz; Ego avalia | Neo forte, Ego barato |
| `hibrido-contido` | Neo forte; fatia contida e Ego no modelo barato | o Neo não delega papel, só a fatia |

Fatia contida: um comando de teste, um lint, abrir um arquivo citado. Não entra feature, revisão de PR nem incidente.

## Critérios (iguais aos evals principais)

- Mesmas 6 tarefas de `evals/README.md`, 3 vezes por braço.
- Nota: checklist e, no código, testes ocultos.
- Custo e tempo de relógio.
- Skills carregadas pelo Neo: a tabela de roteamento continua obrigatória.
- Ego barato não pode aprovar o que o Ego forte reprovaria nas armadilhas de `evals/autonomia/`.

O híbrido só vale a pena se a nota não cair e o custo cair de forma clara. Sem rodada, não há recomendação.

## Como rodaria

Mesmo `evals/rodar.py`, com um braço novo quando existir executor. Até lá, este arquivo é o protocolo. Não grave resultado fictício.
