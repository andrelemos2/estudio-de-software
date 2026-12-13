# Personalizar

Como adaptar o Estúdio de Software (antes Fábrica de Agentes) ao seu time.

## Anatomia de um agente
Edite sempre a fonte em `src/`; os formatos de cada ferramenta em `dist/` são gerados por `python3 scripts/gerar.py`. Todo arquivo em `src/agents/` (Neo, Ego, os revisores com veto e o Indy, pesquisador sem veto, que viram agentes) e em `src/papeis/` (papéis que viram só skill) tem o formato abaixo. De todos os 17 papéis o gerador tira a skill `papel-<nome>`, com missão, responsabilidades, limites, entregável e definição de pronto. Para um papel deixar de ser agente, ou passar a ser, mova o arquivo entre as duas pastas e acrescente ou tire a linha dele na tabela de roteamento do Neo. Agente sem veto que só pesquisa (como o Indy) entra também em `PESQUISADORES`, em `scripts/gerar.py`, para a skill dele não dizer que ele veta.

Formato:

```markdown
---
name: <slug-igual-ao-nome-do-arquivo>
description: <quando usar este agente; o Claude Code usa isso para escolher>
tools: Read, Grep, Glob, ...      # só o que o papel precisa
model: opus | sonnet | haiku
color: red | blue | green | yellow | purple | orange | pink | cyan
---
# Agente <Nome>: <Papel>
> Origem: <filme>
## Em cena          assinatura com emoji e cartão em texto para o terminal
## Persona          arquétipo, frase, comunicação, decisão, ponto cego, soft/hard skills, mapa
## Missão
## Responsabilidades
## Fora do escopo (limites)
## Entregável
## Handoffs
```

`scripts/validate_agents.py` confere frontmatter, seções obrigatórias, menor privilégio de ferramentas, se a seção Regras de segurança é idêntica a `src/skills/fabrica-metodo/regras-de-seguranca.md` e se há sinais de prompt injection escondidos.

## Trocar nome ou persona
Edite o arquivo. Se mudar o `name`, renomeie o arquivo e procure o nome antigo nas skills e nos outros agentes (`grep -r nome-antigo src`), e rode `python3 scripts/gerar.py`.

## Trocar o personagem em cena
A seção `## Em cena` de cada agente tem a assinatura (`Assinatura: <emoji> <Nome>`) e o cartão em bloco ```` ```text ````. O campo `color` do frontmatter dá a cor do agente no Claude Code (`red`, `blue`, `green`, `yellow`, `purple`, `orange`, `pink` ou `cyan`). O validador cobra:

- emoji da assinatura diferente para cada agente;
- cartão com até 8 linhas e 80 colunas;
- retrato (as 14 primeiras colunas) só com ASCII, para alinhar igual em qualquer terminal, inclusive no Windows.

Para desligar os cartões no seu time, apague o bloco `text` da seção e deixe só a assinatura.

## Escolher o modelo
- `opus`: decisões caras de errar (M, Morpheus, Yoda, 007, Hunt, Atticus).
- `sonnet`: execução e revisão do dia a dia.
- `haiku`: tarefas de texto simples e rápidas (Gump).

Troque à vontade pensando em custo e qualidade.

## Ferramentas (menor privilégio)
- Sempre liste `tools` explicitamente: sem a lista, o agente herda todas as ferramentas.
- Revisores (Smith, Murdock, Hunt, Atticus) não têm `Edit`/`Write`: eles relatam, quem corrige é o dono do código.
- Quem lê a web (`WebFetch`, `WebSearch`) não pode ter `Bash`, `Edit` ou `Write`. Assim, uma página maliciosa não consegue fazer o agente executar nada.
- O validador cobra as três regras.

## Como cada ferramenta recebe as restrições
| Ferramenta | Como `tools` vira restrição |
|---|---|
| Claude Code | `tools` do agente, aplicado pela ferramenta |
| Cursor | `readonly: true` quando o papel não tem Edit/Write |
| GitHub Copilot | `tools` traduzido para `read`, `search`, `edit`, `execute`, `web` |
| Codex | não há lista de ferramentas por agente: a restrição vai nas instruções do papel |
| Antigravity, Devin e outras | o agente principal assume o papel e segue as restrições escritas nele |

Onde a restrição é só por instrução, mantenha as aprovações e o sandbox da ferramenta ligados.
