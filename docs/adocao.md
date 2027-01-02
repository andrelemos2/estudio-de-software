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
Os agentes produzem e revisam; as pessoas decidem o que não tem volta. O mandato abaixo é o mesmo da [política de autonomia](../src/skills/estudio-metodo/templates/13-autonomia.md). Enquanto o humano não aceitar a política e configurar a plataforma, o nível é só registro e **todo merge continua com o humano**. Nenhum agente aperta o botão de merge em nenhum nível.

| O quê | Enquanto a política é só registro | Com a política aceita e configurada |
|---|---|---|
| Plano da missão, ADR, deploy, mudança em produção, mensagem para fora | humano | humano |
| Merge de nível 3 (caminhos protegidos e o que não se desfaz revertendo) | humano | humano |
| Merge de níveis 0 a 2 | humano | a plataforma, depois das checagens obrigatórias e do parecer do Ego no commit que entra |
| Comunicação com cliente | humano | humano |

Ações irreversíveis em produção continuam com o humano, qualquer que seja o nível. Em cada missão, o Neo atua sob um mandante declarado (corpo da issue, corpo do PR ou pedido explícito do humano) e usa apenas credenciais concedidas por ele com escopo mínimo, conforme a regra de [identidade por pessoa](identidade-por-pessoa.md). No modo time, cada agente da missão segue o mesmo mandante. Na prática, cada pessoa do time pode "adotar" os agentes da sua área. A pessoa de QA revisa o que Smith e T-800 produzem; a de produto revisa Morpheus; e assim por diante.

## Instalação pinada
Instale a partir de `andrelemos2/estudio-de-software`. Não instale skills `estudio-*` de diretório público nem de outro dono. Depois do clone da tag, confira o SHA (`git log -1 --format='%H'`) e use esse SHA como pin: a tag pode ser reapontada. Skill de terceiro: leia o conteúdo antes; `npx skills add` puxa o GitHub de agora, não o snapshot da auditoria. Detalhes em [SECURITY.md](../SECURITY.md).

## Sessão local e sessão headless
O guia do Claude Code (playbook de 23/12/2026) separa o que vale no laptop do que vale em `claude -p`. Config compartilhada do repositório leva `deny` e, se usar `autoMode`, cada lista preserva `"$defaults"`. `permissions.ask` fica na config local: numa sessão sem humano, `ask` espera o clique para sempre. Headless precisa de `--permission-mode auto` explícito. Não desligue o modo automático no repositório. Audite `/permissions` por regras `allow` antigas (`Bash(git push *)` fura o classificador), `/doctor prompt-audit` e `/context`. Os snippets estão em [SECURITY.md](../SECURITY.md).

### Travas de MCP no Claude Code

Use regras de ferramenta inteira como base de segurança. A [versão 2.1.352](https://github.com/anthropics/claude-code/releases/tag/v2.1.352) anunciou regras `ask` e `deny` por parâmetro de MCP em settings. Em 21/12/2026, o [guia oficial de permissões](https://code.claude.com/docs/en/permissions#match-by-input-parameter) ainda descrevia regras MCP com parênteses em settings como ignoradas. Não dependa dessa sintaxe até testar a versão e o modo de execução efetivos. Para a adoção abaixo, fixe a versão auditada (2.1.353 como referência inicial); versões anteriores não comprovam o recurso novo.

Exemplo para um servidor configurado com o nome `github` e o [catálogo oficial do GitHub MCP](https://github.com/github/github-mcp-server). Confira os nomes efetivos em `/mcp` e no `tool_use` de uma chamada de laboratório. Não copie para produção antes de validar.

<!-- politica-claude-mcp -->
```json
{
  "permissions": {
    "defaultMode": "default",
    "disableBypassPermissionsMode": "disable",
    "allow": [
      "mcp__github__pull_request_read",
      "mcp__github__list_pull_requests",
      "mcp__github__search_pull_requests"
    ],
    "ask": [
      "mcp__github__create_pull_request",
      "mcp__github__update_pull_request",
      "mcp__github__projects_write"
    ],
    "deny": [
      "mcp__github__merge_pull_request",
      "mcp__github__pull_request_review_write"
    ]
  }
}
```

Este bloco é da **máquina com humano** (`.claude/settings.local.json` ou o settings do laboratório). Não o copie para o `.claude/settings.json` compartilhado do repositório: `ask` trava sessão headless. No repositório, use o recorte abaixo, com as mesmas escritas em `deny`.

<!-- politica-claude-mcp-headless -->
```json
{
  "permissions": {
    "disableBypassPermissionsMode": "disable",
    "allow": [
      "mcp__github__pull_request_read",
      "mcp__github__list_pull_requests",
      "mcp__github__search_pull_requests"
    ],
    "deny": [
      "mcp__github__create_pull_request",
      "mcp__github__update_pull_request",
      "mcp__github__projects_write",
      "mcp__github__merge_pull_request",
      "mcp__github__pull_request_review_write"
    ]
  }
}
```

- Leitura identificada em `allow` não pede confirmação. Toda criação (inclusive rascunho), edição de PR e escrita em Projects pede humano quando há alguém na sessão; merge e escrita de review ficam fora do alcance do agente. Não aprove em lote nem escolha "sempre permitir". Em sessão sem humano, escrita de MCP fica em `deny` e não executa.
- Não coloque `disableAutoMode` neste exemplo. O modo automático continua valendo para o resto da sessão; as travas de MCP são deny/ask/allow por ferramenta inteira.
- `draft` é opcional no [schema de criação](https://github.com/github/github-mcp-server/blob/main/pkg/github/pullrequests.go). Na implementação oficial, [OptionalParam](https://github.com/github/github-mcp-server/blob/main/pkg/github/params.go) retorna o valor zero do booleano se o campo não vier. Omitir o campo não equivale a enviar `false` ao matcher: uma regra `draft:false` não casa com a ausência. O servidor pode aplicar o valor padrão depois da checagem. Nunca combine `allow` irrestrito da criação com esse filtro e nunca retire a trava de ferramenta inteira para liberar rascunhos.
- `owner` e `repo` são campos distintos no MCP oficial. `repo` recebe o nome simples, não `owner/repo`; uma regra por campo não é uma condição AND. Projects usa `projects_write` e pode identificar um item por ID sem repo. Um filtro de repo, owner, grafia ou campo opcional não é fronteira de autorização.
- Se a organização quiser rascunho sem confirmação, ofereça uma ferramenta separada que imponha rascunho no servidor (validação estrita, sem promover a ready, destino autorizado) e permita só essa ferramenta auditada. Para qualquer outro caso, mantenha `ask` da criação inteira; se não houver confirmação humana confiável, não exponha a escrita.
- `deny` prevalece sobre `ask`, que prevalece sobre `allow`. Use a configuração gerenciada pelo administrador, desabilite o bypass de permissões, revise regras herdadas e limite o catálogo no servidor a essas ferramentas necessárias. Não permita curingas de escrita. Um nome não reconhecido pede revisão antes da adoção, não acesso automático.
- Permissão de cliente não protege chamadas por Bash, API, `gh`, outro MCP, conectores ou aliases. Restrinja credenciais, destinos, egress e catálogo de ferramentas na plataforma; o agente não deve ter credencial/caminho capaz de mesclar, publicar ou aprovar por conta própria. Proteção de branch, revisão humana e checagens obrigatórias continuam valendo. Nenhuma configuração local substitui esses controles.

### Controles equivalentes no Codex

O [config-reference](https://developers.openai.com/codex/config-reference) permite limitar ferramentas e pedir aprovação por ferramenta. Exemplo de **fragmento** de TOML para um servidor `github` já configurado por um administrador; não contém URL, comando ou credencial.

<!-- politica-codex-mcp -->
```toml
approval_policy = "on-request"
approvals_reviewer = "user"

[mcp_servers.github]
default_tools_approval_mode = "prompt"
enabled_tools = [
  "pull_request_read", "list_pull_requests", "search_pull_requests",
  "create_pull_request", "update_pull_request", "projects_write"
]
disabled_tools = ["merge_pull_request", "pull_request_review_write"]

[mcp_servers.github.tools.pull_request_read]
approval_mode = "approve"

[mcp_servers.github.tools.list_pull_requests]
approval_mode = "approve"

[mcp_servers.github.tools.search_pull_requests]
approval_mode = "approve"
```

Para servidor de plugin, a política fica em `plugins.<plugin>.mcp_servers.<server>`; confira o ID efetivo. O exemplo não autoriza todos os servidores, nem transforma `approval_policy` em controle por argumento. `enabled_tools` limita o catálogo e `disabled_tools` é aplicado depois. Escritas expostas herdam `prompt`, com revisor humano: não use `auto_review` para esses atos. Verifique que a política manda negar caso não exista humano disponível; se não der para garantir, use um perfil somente leitura (retire as três ferramentas de escrita do catálogo e da credencial).

Não há equivalência declarativa por parâmetro comprovada nesse exemplo. [Hooks PreToolUse](https://developers.openai.com/codex/hooks) podem negar chamadas MCP suportadas por argumento, mas `permissionDecision: "ask"` não é suportado no Codex: não use essa saída para impor confirmação. Hooks dependem da versão, caminho de execução e confiança; falha ou ausência não é uma barreira segura. Para recortes por repo/rascunho, imponha a regra no servidor autorizado. Não instale hooks nem configurações no plugin Estúdio.

### Validação das permissões

Rode `python3 scripts/test_permissoes_mcp.py -v` e `python3 scripts/test_adocao_segura.py -v`. O primeiro lê os exemplos deste guia e testa o contrato offline, inclusive o caso de `draft` omitido; não testa o interpretador de permissões do CLI. O segundo confere snippets compartilhados sem `ask`, `autoMode` com `"$defaults"`, JSON válido e links entre os docs. A validação de manifesto do plugin também não testa permissões. Antes da adoção, execute a [matriz de laboratório](validar-permissoes-mcp.md) com servidor simulado, sem credenciais nem repositórios reais, nas versões efetivas de Claude Code e Codex. Ausência de evidência, nome diferente ou chamada bloqueada que chegou ao servidor impede liberar a escrita.

## Quarta camada: gateway externo
Onde o limite de papel é só instrução (Codex, Antigravity, Devin), um gateway na frente do modelo e das ferramentas pode avaliar prompt, resposta e chamada. A política falha fechada: provedor fora do ar, chave recusada ou erro **nega** a chamada. Suba primeiro em modo **só logs**, confira o que teria sido negado e só então ligue o bloqueio. Isso não substitui deny, sandbox nem o humano nas ações irreversíveis.

## Distribuição corporativa
O [release 2.1.352](https://github.com/anthropics/claude-code/releases/tag/v2.1.352) anunciou `pluginRedirects` em configuração gerenciada para migrar a instalação para uma cópia auditada. Use 2.1.353 ou versão posterior auditada: a [2.1.353](https://github.com/anthropics/claude-code/releases/tag/v2.1.353) corrigiu a perda de configuração, segredo e dados quando o marketplace antigo removia o plugin com `forceRemoveDeletedPlugins` ligado.

Exemplo de migração para administradores, não de instalação obrigatória:

```json
{
  "extraKnownMarketplaces": {
    "estudio-interno": {
      "source": { "source": "github", "repo": "sua-org/estudio-de-software", "ref": "vX.Y.Z-auditada" }
    }
  },
  "pluginRedirects": {
    "estudio@estudio-de-software": "estudio@estudio-interno"
  }
}
```

Substitua a tag de exemplo por uma tag protegida, confronte o SHA auditado (a tag sozinha não basta) e confirme o marketplace autorizado. O redirecionamento preserva o estado habilitado e opções não secretas conforme o release; não confunda com obrigar a habilitação em `enabledPlugins`. Se o administrador exigir habilitação, trate isso como decisão separada. Antes de aplicar, verifique em ambiente descartável os dois estados, a configuração efetiva, dados/opções e volta atrás. Não copie nem exponha segredos; reconfigure credenciais necessárias pelo fluxo autorizado. Mantenha o marketplace antigo disponível até confirmar a migração. Não redirecione em cadeia. Revise referências antigas em settings do projeto e, se usado, o extra `estudio-cena`. O redirecionamento sozinho não restringe outras origens; avalie `strictKnownMarketplaces` e demais controles gerenciados com o administrador.

## Medindo se está funcionando
Escolha três números e olhe na retro:
- Tempo da abertura ao fechamento de uma missão.
- Bugs que escaparam para produção por missão.
- Quantas vezes um portão reprovou e por quê (é bom que reprove às vezes).
