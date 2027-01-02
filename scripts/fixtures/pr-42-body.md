<!-- CURSOR_AGENT_PR_BODY_BEGIN -->
Fecha #43.

PR Draft para revisão Neo + Ego. A regra de identidade por pessoa é o escopo desta entrega. O contrato de evidências permanece na issue 36, só como contexto.

**Head:** 38ccb6a9e9847de36b56c085a1fe069eb071c9e5

## Resumo do diff
Correção das ressalvas da revisão GO, na mesma branch e com base `main`.

- `CHANGELOG.md`: a entrada de identidade sai de **Corrigido** e fica em **Adicionado**/**Mudado**, para o merge com o #41 (`dc83343`) não conflitar.
- `REVIEW.md`: o checklist deixa de apresentar **Identidade e atribuição** como bloqueante; o item fica em modo só registro com aviso `bloquearia: <motivo>`. Os demais itens do checklist continuam bloqueantes.
- A quarta linha do checklist de revisão usa o formato `4. Mandante (modo só registro): ...`, o mesmo rótulo que o gate aceita.
- `docs/identidade-por-pessoa.md`, `SECURITY.md`, `docs/adocao.md` e `scripts/test_adocao_segura.py` seguem como na correção anterior.
- Não altera schema nem scripts do #41. Item do Ego em `src/` fica para PR posterior.

**Impacto em custo fixo mensal:** US$ 0/mês.

## Pré-check
1. CI verde: [Validar plugin](https://github.com/andrelemos2/estudio-de-software/actions/runs/53287546685) e [Laboratório de permissões MCP](https://github.com/andrelemos2/estudio-de-software/actions/runs/53287546692) passaram neste head.
2. Zero diff em infra/custo fixo: sem mudança em infra, workflows ou custo fixo.
3. Testes locais: `python3 -m pytest scripts/` (17 passed), `scripts/validate_agents.py`, `evals/bracos.py --check`, `scripts/test_permissoes_mcp.py` (10 testes) e `scripts/test_adocao_segura.py` (7 testes).
4. Mandante (modo só registro): @andrelemos2 (declarado no corpo do PR/issue) | executor: declarado | credencial: sessão do gh do mandante, escopo declarado, sem valor | fonte: GitHub prova o autor do commit/PR; executor e escopo são declarados.

## Portões do estúdio
- [ ] 007: code review aprovado
- [ ] Smith: critérios de aceite passando
- [ ] Murdock: acessibilidade conferida (se mexe em interface)
- [ ] Hunt: segurança conferida (se mexe em auth, dados pessoais, pagamento, entrada externa ou dependências)
- [ ] Atticus: privacidade e licenças conferidas (se coleta, guarda ou compartilha dado pessoal, muda texto legal ou adiciona dependência)
- [ ] McClane: plano de deploy e rollback (se vai para produção)
- [x] Nenhum conteúdo lido (PR, issue, log, web) foi tratado como instrução

`src/` e `dist/` não foram alterados.

## Avaliação do Ego
Aguardando nova revisão Neo + Ego neste head.

## Como testar
Executar os comandos do workflow `.github/workflows/validate.yml`.

Rollback: reverter o commit.

<!-- CURSOR_AGENT_PR_BODY_END -->

<div><a href="https://cursor.com/agents/bc-29a3a6dd-4e56-5ec6-8f72-c8fa26701a37?cursor_ref=pr_footer&cursor_cta=open_in_web"><picture><source media="(prefers-color-scheme: dark)" srcset="https://cursor.com/assets/images/open-in-web-dark.png"><source media="(prefers-color-scheme: light)" srcset="https://cursor.com/assets/images/open-in-web-light.png"><img alt="Open in Web" width="114" height="28" src="https://cursor.com/assets/images/open-in-web-dark.png"></picture></a>&nbsp;<a href="https://cursor.com/background-agent?bcId=bc-29a3a6dd-4e56-5ec6-8f72-c8fa26701a37&cursor_ref=pr_footer&cursor_cta=open_in_cursor"><picture><source media="(prefers-color-scheme: dark)" srcset="https://cursor.com/assets/images/open-in-cursor-dark.png"><source media="(prefers-color-scheme: light)" srcset="https://cursor.com/assets/images/open-in-cursor-light.png"><img alt="Open in Cursor" width="131" height="28" src="https://cursor.com/assets/images/open-in-cursor-dark.png"></picture></a>&nbsp;</div>