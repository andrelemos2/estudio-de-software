# Guia de adoção

## Comece pelo Neo
O jeito mais simples de adotar o Estúdio de Software, e o que mediu melhor nos [evals](../evals/resultados/CONCLUSAO.md), é usar o Neo como agente principal: ele cobre os 17 papéis numa conversa só. No Claude Code, coloque `"agent": "estudio:neo-agente-unico"` no `.claude/settings.json` do projeto. Nas outras ferramentas, o `AGENTS.md` já pede isso.

Os níveis abaixo valem para quem quer o **modo time**, com cada papel num agente separado. Ligar todos os agentes no primeiro dia gera cerimônia demais para pouco ganho. Adote em níveis e só suba quando o nível atual estiver natural para o time.

## Nível 1: a dupla (semana 1 e 2)
**Agentes:** 007 (Staff Engineer) e Smith (QA Lead).
**Comandos:** `/estudio:review`.

- Toda mudança passa por `/estudio:review` antes do merge.
- Objetivo: criar o hábito de "ninguém aprova o próprio trabalho".
- Sinal para subir de nível: o time confia no veredito do Smith e os comentários do 007 viram padrão do código.

## Nível 2: o núcleo (semana 3 a 6)
**Agentes:** + M, Morpheus, Q, Trinity, Hunt.
**Comandos:** + `/estudio:missao`, `/estudio:daily`, `/estudio:fechar`.

- Features novas entram como missão, com PRD e critérios de aceite antes do código.
- Hunt entra sempre que a mudança toca login, permissões, dados pessoais ou pagamento.
- Daily de 5 minutos com `/estudio:daily` lendo os `STATUS.md`.
- Sinal para subir: as missões fecham com Definição de Pronto conferida, sem retrabalho grande.

## Nível 3: o time completo
**Agentes:** + Yoda, T-800, Murdock, Wonka, Maguire, Atticus, McClane, Beane, Indy, Gump.
**Comandos:** + `/estudio:adr`, `/estudio:incidente`, `/estudio:retro`.

- Toda interface passa por Wonka antes e por Murdock depois.
- Decisões caras de desfazer viram ADR com Yoda.
- Atticus entra quando a missão coleta, guarda ou compartilha dado pessoal, ou adiciona dependência com licença nova. Se o produto trata dado sensível (saúde, biometria, dados de criança), traga o Atticus já no nível 2.
- Incidentes seguem `/estudio:incidente` e terminam em postmortem e runbook.
- Retro a cada duas semanas com `/estudio:retro`.

## Onde os humanos ficam
Os agentes produzem e revisam; as pessoas decidem. Em todo nível:
- Um humano aprova o plano da missão, o merge e o deploy.
- Um humano aprova qualquer comunicação com cliente.
- Um humano aceita ADRs.

Na prática, cada pessoa do time pode "adotar" os agentes da sua área. A pessoa de QA revisa o que Smith e T-800 produzem; a de produto revisa Morpheus; e assim por diante.

No Claude Code 2.1.352 ou mais novo, a mesma regra também cabe em permissão. Regras `ask` e `deny` podem olhar um parâmetro de ferramenta MCP. Os nomes de servidor, ferramenta, parâmetro e repositório abaixo são exemplo: ajuste ao MCP que o time usa. Confira o nome real no bloco `tool_use` de uma chamada, porque cada servidor nomeia os campos do seu jeito.

Leitura segue livre. Criar PR, ou mudar coluna de board, em repositório de produção pede um humano. Merge fica negado: nenhum agente aperta esse botão. Rascunho fica livre quando o MCP tem ferramenta própria para isso, ou quando a chamada de rascunho manda `draft:true` e a trava olha `draft:false`.

```json
{
  "permissions": {
    "allow": [
      "mcp__github__get_pull_request",
      "mcp__github__list_pull_requests",
      "mcp__github__search_pull_requests",
      "mcp__github__create_pull_request",
      "mcp__github__create_draft_pull_request"
    ],
    "ask": [
      "mcp__github__create_pull_request(repo:sua-org/*)",
      "mcp__github__create_pull_request(draft:false)",
      "mcp__github__update_project_item(repo:sua-org/*)"
    ],
    "deny": [
      "mcp__github__merge_pull_request"
    ]
  }
}
```

`allow` leva só o nome da ferramenta. O recorte fino fica em `ask` e `deny`. Cada regra cita um parâmetro; para olhar `owner` e `repo`, escreva duas. A regra `repo:sua-org/*` pede confirmação em qualquer PR desse repositório, rascunho incluso. Para liberar o rascunho no mesmo repositório, tire a regra de `repo` e fique com `draft:false`, depois de conferir que o servidor sempre envia `draft`. Parâmetro omitido não casa: se o MCP cria PR pronto sem mandar `draft`, a regra `draft:false` não segura essa chamada. Aí a trava útil é o repositório, ou negar a ferramenta inteira. `deny` ganha de `ask`, e `ask` ganha de `allow`. Antes da 2.1.352, regra `mcp__` com parênteses no `settings.json` era ignorada: confira `claude --version` e `claude doctor`.

## Distribuição corporativa
Organização que precisa rodar só uma cópia auditada do plugin espelha o Estúdio num marketplace próprio e aponta o Claude Code para essa cópia com `pluginRedirects`. A chave só vale em configuração gerenciada (console, MDM ou `managed-settings.json`), no Claude Code 2.1.352 ou mais novo. Prefira 2.1.353: a 2.1.352 podia apagar dados do plugin antes do redirecionamento.

O formato é `{ "<plugin>@<marketplace-antigo>": "<plugin>@<marketplace-novo>" }`. Quem tinha o plugin ligado continua com ele ligado; quem tinha desligado continua desligado. Opções que não são segredo acompanham. Segredo e pasta de dados ficam no id antigo.

```json
{
  "extraKnownMarketplaces": {
    "estudio-interno": {
      "source": { "source": "github", "repo": "sua-org/estudio-de-software" }
    }
  },
  "enabledPlugins": {
    "estudio@estudio-interno": true
  },
  "pluginRedirects": {
    "estudio@estudio-de-software": "estudio@estudio-interno"
  }
}
```

Troque `sua-org/estudio-de-software` pelo repositório da cópia auditada, fixada numa tag. O marketplace novo precisa estar em `extraKnownMarketplaces`, liberado pela política da organização e listar o plugin. Coloque o id novo também em `enabledPlugins`. Não redirecione em cadeia. Arquivo de settings do repositório não é reescrito: se o projeto ainda liga `estudio@estudio-de-software`, atualize esse arquivo. Se o time usa o extra `estudio-cena`, espelhe e redirecione `estudio-cena@estudio-de-software` do mesmo jeito.

## Medindo se está funcionando
Escolha três números e olhe na retro:
- Tempo da abertura ao fechamento de uma missão.
- Bugs que escaparam para produção por missão.
- Quantas vezes um portão reprovou e por quê (é bom que reprove às vezes).
