# Quadro guiado por resultado

Proposta para ligar os rituais do Estúdio de Software a colunas de um quadro, mirando o GitHub Projects. Ainda não há automação: o texto define as colunas, quem move o card e com qual resultado.

A regra é uma só: **o card só muda de coluna com um resultado declarado.** Os resultados são poucos e os mesmos em todo ritual:

| Resultado | Quer dizer | Quem declara |
|---|---|---|
| aprovado | a etapa cumpriu a definição de pronto e passou pela avaliação ou pelo portão | Ego, revisor com veto ou humano, conforme a etapa |
| retrabalho | voltou para quem fez, com os bloqueantes escritos | Ego ou revisor com veto |
| bloqueado | não anda sem algo de fora: resposta do humano, dependência, checagem que não rodou | quem conduz, com o motivo |
| aguardando humano | só falta uma decisão que é do humano (merge, deploy, aceite, "pode começar") | quem conduz |

O resultado fica escrito em dois lugares: no `STATUS.md` da missão (coluna "Avaliação do Ego", tabelas "Aprovações" e "Checagens pendentes") e num comentário curto no card. Parecer sem veredito (o agente parou no meio, estourou o limite de turnos ou não deu a linha de veredito) não é resultado: o card fica onde está.

## Colunas

| Coluna | O que está ali |
|---|---|
| Entrada | pedido que ainda não virou missão |
| Plano | o M está montando o plano, ou um ADR está sendo escrito |
| Em execução | etapas do plano sendo feitas (Neo, ou o papel dono no modo time) |
| Avaliação | a entrega está com o Ego |
| Portões | o diff está com os revisores com veto (`review`) |
| Aguardando humano | só falta a decisão do humano |
| Bloqueada | não anda sem algo de fora |
| Lançamento | mergeado, fechamento e kit de lançamento em curso |
| Fechada | `Estado: fechada` no `STATUS.md` |
| Incidente | fura a fila: está em produção agora |

## Os 8 rituais

| Ritual | Fase (coluna de onde parte) | Resultados possíveis e próxima coluna |
|---|---|---|
| `missao` | Entrada | plano pronto → Aguardando humano ("pode começar"); com o sim registrado em "Aprovações" → Em execução; pergunta sem resposta → Bloqueada |
| `adr` | Plano | ADR proposto → Aguardando humano; aceito e registrado → Em execução; rejeitado → Plano |
| `avaliar` (Ego) | Avaliação | APROVADA ou APROVADA COM RESSALVAS → próxima etapa do plano, ou Portões se a etapa era a implementação; REPROVADA → Em execução (retrabalho, no máximo 2 rodadas); REPROVADA na 2ª rodada → Bloqueada, com os bloqueantes para o humano |
| `review` | Portões | nenhum portão bloqueou → Aguardando humano (merge); algum bloqueou → Em execução (retrabalho); portão sem parecer → fica em Portões |
| `fechar` | Lançamento | Definição de Pronto completa → Fechada; faltou algo → volta para a coluna da etapa que falta (retrabalho) ou Bloqueada, se depende de fora |
| `incidente` | Incidente | mitigação pronta para aplicar → Aguardando humano (autorização registrada no postmortem); mitigado → Em execução (correção e postmortem); postmortem e runbook prontos → Fechada |
| `daily` | qualquer uma | não move card. Aponta cards parados há mais de um dia e cards em Bloqueada ou Aguardando humano, com o dono |
| `retro` | qualquer uma | não move card de missão. Cada ação de melhoria vira um card novo em Entrada, com dono e o arquivo do estúdio que muda |

## Como montar no GitHub Projects
1. Crie um projeto (tabela ou quadro) e um campo de seleção única "Status" com as colunas acima, nessa ordem.
2. Uma issue por missão, com o link da pasta `docs/missoes/<slug>/` na descrição. O card é a issue.
3. Nos fluxos prontos do Projects, ligue "item adicionado → Entrada" e "PR mergeado → Lançamento". Deixe "item fechado → Fechada" só se a issue for fechada pelo `fechar`.
4. As outras mudanças de coluna são do ritual que declarou o resultado. Enquanto não houver automação, quem conduz a sessão move o card e comenta o resultado.

Ponto a decidir antes de automatizar: mover card e comentar em issue é ação fora do projeto. Pelo método, isso pede o humano. A automação faria sentido só para os resultados que não são do humano (aprovado, retrabalho, bloqueado), e nunca para Aguardando humano → frente.

## Referência
O desenho vem dos quadros da Mastra Factory, em que cada fase tem a lista de fases para onde o card pode ir e Building e Review formam o laço de retrabalho ([mastra-ai/mastra#28568](https://github.com/mastra-ai/mastra/pull/28568), [#28876](https://github.com/mastra-ai/mastra/pull/28876)). O vocabulário fixo de resultados (aprovado, retrabalho, bloqueado) é deste estúdio: nos PRs da Mastra que li, quadros salvos não guardam resultados, só as fases permitidas.

## Plano e parecer do Ego junto da issue (artefatos de issue)
O GitHub deixa anexar documentos Markdown, HTML e links a uma issue ([changelog, GA em 10/12/2026](https://github.blog/changelog/2026-12-10-issue-artifacts-ga/), [manual do `gh issue artifact create`](https://cli.github.com/manual/gh_issue_artifact_create)). Isso pode deixar o plano e a avaliação do Ego visíveis no card, sem abrir a pasta da missão.

Ainda não testado. Para testar numa issue de teste, com um `gh` recente (o comando não existe no `gh` 2.89):

```bash
gh issue artifact create <issue> docs/missoes/<slug>/00-plano.md --type plan --name "Plano de missão"
gh issue artifact create <issue> --body-file avaliacao-ego-rodada-1.md --name "Avaliação do Ego, rodada 1"
gh issue artifact list <issue>
```

Cuidados antes de virar regra:
- O artefato é uma cópia. A fonte da verdade continua no git (`STATUS.md` e entregáveis); se o plano mudar, o artefato fica velho.
- Anexar numa issue é publicar: em repositório público, qualquer pessoa lê. O parecer do Ego pode citar código, logs ou dado sensível. Pelo método, publicar fora do projeto pede o humano.
- O recurso ainda está marcado como prévia no manual do `gh`.
