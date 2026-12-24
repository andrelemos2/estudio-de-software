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

## Avaliar (depois de cada tarefa, ou de novo)
A avaliação do Ego já roda sozinha depois de cada tarefa. `/estudio:avaliar` (ou `estudio-avaliar`) pede de novo o parecer, ou avalia algo feito fora do estúdio. O Ego só lê e roda checagens.

## Revisão da manhã (depois de merges)
`/estudio:manha [desde]` → lista merges e reverts do período, liga cada revert ao PR de origem, ao nível de risco e ao commit que o Ego avaliou, e propõe a regra ou o teste que teria pegado o erro. No Claude Code, aproveita para olhar `/context`, `/doctor prompt-audit` e `/permissions` (regras `allow` antigas). Registra em `docs/missoes/revisao-da-manha.md` e atualiza as "Métricas do estúdio" das missões com a janela de 7 dias aberta. Não reverte, não faz merge e não muda a política de autonomia: propõe ao humano.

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
`/estudio:fechar <missão>` → M confere a Definição de Pronto, Gump atualiza changelog e docs, Maguire monta o kit de lançamento, Beane agenda a leitura das métricas. A missão só fecha com as "Métricas do estúdio" preenchidas (PRs com merge, revertidos em 7 dias, quantos sem revisão humana, por nível de risco).

## Retro (a cada duas semanas)
`/estudio:retro <período>` → números objetivos, uma linha de cada agente ("funcionou" e "atrapalhou"), até três ações com dono. No Claude Code, inclui o que `/doctor prompt-audit`, `/permissions` e `/context` mostraram sobre instrução demais, regra `allow` larga e peso do `CLAUDE.md`.
