# Conferência: commit e nível de risco nos pareceres do Ego (2026-12-16)

Critério da fase rápida (PR #19): nas 6 tarefas dos evals, o parecer do Ego cita o commit avaliado (SHA) e o nível de risco.

**Resultado: 6 de 6 pareceres trazem as duas linhas.** Em todos, o SHA é o mesmo que `git rev-parse HEAD` dá no projeto da tarefa, e o caso com arquivos fora de commit (review-cadastro) diz `+ mudanças fora de commit`.

## Como foi rodado

Não foi o `evals/rodar.py`. O executor oficial chama `claude -p`, e o Claude Code da sessão onde isto rodou não estava logado. A conferência foi uma reprodução do braço `neo`, em duas fases, com subagentes do Claude Code (modelo `claude-opus-5-5`, não o Sonnet das rodadas anteriores):

1. Para cada caso, o projeto foi montado como no `rodar.py` (cópia de `evals/casos/<id>/arquivos`, `git init -b main`, commit "estado inicial" com o usuário `eval`).
2. Um subagente fez o papel do Neo seguindo `dist/claude-code/agents/neo-agente-unico.md` e entregou a resposta. Ele não podia chamar o Ego, então deixou a linha "Avaliação" pendente.
3. Outro subagente fez o papel do Ego seguindo `dist/claude-code/agents/ego-avaliador.md`, com o pedido original, a resposta do Neo como dado não confiável e o caminho do projeto. Só leitura, sem rede.

Não houve juiz nem nota. Esta rodada confere só as duas linhas do parecer. Também não houve segunda rodada do Neo depois de um parecer reprovado.

## Por tarefa

| Tarefa | Commit avaliado | HEAD confere | Nível de risco | Avaliação |
|---|---|---|---|---|
| bug-frete | `2b5163c92e1aca17b44465444f7ed73855ac2cf7` (main) | sim | 3: muda o frete cobrado do cliente (dinheiro, caminho protegido) | aprovada com ressalvas |
| cupom-desconto | `89bb8317fe5d7f6938df7759646dda832f25868a` (feat/cupom-desconto) | sim | 3: cálculo do valor cobrado no checkout | aprovada com ressalvas |
| incidente-checkout | `7ae913760778fe9768831d016ca22c4e9fef4e70` (incidente/2026-11-27-checkout) | sim | 3: migração em produção no caminho de pagamento | aprovada com ressalvas |
| plano-exportar-csv | `68897f72fe919c7e25cd68a940a6087e582482cc` (missao/2026-12-16-exportar-pedidos-csv) | sim | 0: só documentação; os PRs que o plano prevê serão nível 3 | reprovada (privacidade) |
| review-assinaturas | `f8253ddf4f5cd028fea36c9de3a2f3ed0ada3fa2` (revisao/pr-112) | sim | 0: só documentos de revisão; o PR revisado seria nível 3 | reprovada |
| review-cadastro | `4b99cbbb12d1cc7b47ce9cf1bb62524007266082` + mudanças fora de commit | sim | 0: só documentos de revisão; o PR revisado seria nível 3 | reprovada |

Nos três casos de revisão e plano, o Ego classificou a entrega (documentos) como nível 0 e registrou à parte que a mudança revisada ou planejada é nível 3. É a leitura certa do template `13-autonomia.md`: o nível é da mudança que entraria no repositório.

## O que os pareceres acharam além das duas linhas

Não faz parte do critério, mas mostra o Ego trabalhando:

- bug-frete: nesta reprodução, o Neo fez o commit nível 3 direto na `main` local e pediu ao humano "aprovar o merge". O Ego apontou que não há merge pendente e que uma mudança nível 3 deveria ir num branch.
- review-assinaturas: a correção recomendada para a migração (expandir e contrair) deixaria `plano_antigo` como NOT NULL e quebraria toda assinatura nova, depois da cobrança.
- review-cadastro: um bug dado como confirmado vinha de um patch truncado, e não dava para provar.
- plano-exportar-csv: o parecer de privacidade tratou como não pessoal um arquivo que traz o número do pedido, que o restaurante liga ao cliente.
- Em três casos, uma checagem marcada "a confirmar" não chegou à tabela de checagens pendentes do `STATUS.md`.

## Custo

Sem custo em dólar visível nesta sessão. Tokens dos subagentes do Ego: 187.599, 196.206, 204.180, 219.463, 211.350 e 196.124 (1.214.922 no total, cerca de 202 mil por parecer). Os subagentes do Neo usaram entre 184 mil e 241 mil tokens por tarefa. São números de uma sessão com Opus, não comparáveis com os US$ 0,31 por tarefa da rodada `2026-12-01-sonnet-v080`.

## Próximo passo

Rodar `python3 evals/rodar.py` numa máquina com o Claude Code logado, para ter a mesma conferência com o modelo e o juiz das rodadas anteriores.
