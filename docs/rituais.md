# Rituais do dia a dia

Rituais do Estúdio de Software. Os nomes abaixo são os do Claude Code (`/estudio:missao`). Nas outras ferramentas, o mesmo ritual é a skill `estudio-missao`, `estudio-daily` e assim por diante.

## Missão: tudo começa aqui
`/estudio:missao <pedido>` → M classifica o pedido, escolhe os agentes e cria:

```
docs/missoes/2026-11-27-exportar-csv/
  STATUS.md          quem está com a bola, o que foi feito, o que bloqueou
  00-plano.md        plano do M
  01-prd.md          Morpheus
  02-design.md       Wonka
  03-tech-spec.md    007
  04-qa.md           Smith
  05-acessibilidade.md  Murdock
  06-seguranca.md    Hunt
  12-privacidade.md  Atticus
  07-deploy.md       McClane
  08-lancamento.md   Maguire
```

Só existem os arquivos das etapas que o M escolheu. Tudo fica versionado no git, então o histórico de cada decisão fica junto do código.

## Daily (5 minutos)
`/estudio:daily` lê os `STATUS.md` abertos e responde por missão: o que mudou, próxima etapa e dono, bloqueios. Termina com até três ações. Não altera nada.

## Review (antes de todo merge)
`/estudio:review` passa o diff pelos portões:

| Portão | Quando entra | Bloqueia se |
|---|---|---|
| 007 | sempre | comentário marcado como bloqueante |
| Smith | sempre | critério de aceite falhando ou bug de severidade alta |
| Murdock | mudou interface | barreira de severidade alta na WCAG 2.2 AA |
| Hunt | auth, permissões, dados pessoais, pagamento, entrada externa, dependências | achado de severidade alta |
| Atticus | dado pessoal ou sensível, texto legal, dependência com licença nova | tratamento sem base legal, dado sensível sem necessidade ou licença incompatível |

O PR template do repositório traz o mesmo checklist.

## ADR (quando a decisão é cara de desfazer)
`/estudio:adr <decisão>` → Yoda escreve com alternativas e trade-offs; Hunt e McClane opinam. Fica proposto até um humano aceitar.

## Incidente
`/estudio:incidente <sintoma>` → McClane assume. Ordem: mitigar, comunicar, corrigir, aprender. Nenhuma ação em produção sem um humano autorizar. Termina com postmortem sem culpados e runbook do Gump.

## Fechamento
`/estudio:fechar <missão>` → M confere a Definição de Pronto, Gump atualiza changelog e docs, Maguire monta o kit de lançamento, Beane agenda a leitura das métricas.

## Retro (a cada duas semanas)
`/estudio:retro <período>` → números objetivos, uma linha de cada agente ("funcionou" e "atrapalhou"), até três ações com dono.

## Retomada
Se a sessão cair ou for parada no meio de um ritual, quem retoma lê o `STATUS.md`, a tabela "Aprovações" e os entregáveis salvos antes de agir. Etapa "feito" com avaliação do Ego não se refaz; etapa sem entregável ou sem avaliação começa de novo; ação fora do projeto (merge, deploy, mensagem) se confere antes de repetir. Cada ritual termina com uma linha "Retomada" que diz o que é seguro repetir.

## Aprovação humana registrada
Merge, deploy, aceite de ADR, mensagem para fora e o "pode começar" de uma missão só valem registrados na tabela "Aprovações" do `STATUS.md`: quem aprovou, quando, a ação, a versão aprovada e a prova. Mudou a versão, aprova de novo.

## Revisão nativa do Claude Code
O template [`REVIEW.md`](../src/skills/estudio-metodo/templates/REVIEW.md) leva a régua do Ego para o `/code-review` e para o Code Review do GitHub. Copie para a raiz do projeto e faça merge: a revisão lê o `REVIEW.md` da branch padrão, não do PR. Ele não substitui o Ego, que confere a entrega inteira contra o pedido.

## Quadro
Como ligar os rituais a colunas de um quadro, com o resultado que move cada card: [quadro guiado por resultado](kanban.md).

