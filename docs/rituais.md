# Rituais do dia a dia

Rituais do Estúdio de Software (antes Fábrica de Agentes). Os nomes abaixo são os do Claude Code (`/fabrica:missao`). Nas outras ferramentas, o mesmo ritual é a skill `fabrica-missao`, `fabrica-daily` e assim por diante.

## Missão: tudo começa aqui
`/fabrica:missao <pedido>` → M classifica o pedido, escolhe os agentes e cria:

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
`/fabrica:daily` lê os `STATUS.md` abertos e responde por missão: o que mudou, próxima etapa e dono, bloqueios. Termina com até três ações. Não altera nada.

## Review (antes de todo merge)
`/fabrica:review` passa o diff pelos portões:

| Portão | Quando entra | Bloqueia se |
|---|---|---|
| 007 | sempre | comentário marcado como bloqueante |
| Smith | sempre | critério de aceite falhando ou bug de severidade alta |
| Murdock | mudou interface | barreira de severidade alta na WCAG 2.2 AA |
| Hunt | auth, permissões, dados pessoais, pagamento, entrada externa, dependências | achado de severidade alta |
| Atticus | dado pessoal ou sensível, texto legal, dependência com licença nova | tratamento sem base legal, dado sensível sem necessidade ou licença incompatível |

O PR template do repositório traz o mesmo checklist.

## ADR (quando a decisão é cara de desfazer)
`/fabrica:adr <decisão>` → Yoda escreve com alternativas e trade-offs; Hunt e McClane opinam. Fica proposto até um humano aceitar.

## Incidente
`/fabrica:incidente <sintoma>` → McClane assume. Ordem: mitigar, comunicar, corrigir, aprender. Nenhuma ação em produção sem um humano autorizar. Termina com postmortem sem culpados e runbook do Gump.

## Fechamento
`/fabrica:fechar <missão>` → M confere a Definição de Pronto, Gump atualiza changelog e docs, Maguire monta o kit de lançamento, Beane agenda a leitura das métricas.

## Retro (a cada duas semanas)
`/fabrica:retro <período>` → números objetivos, uma linha de cada agente ("funcionou" e "atrapalhou"), até três ações com dono.
