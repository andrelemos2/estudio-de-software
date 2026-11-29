# Changelog

## [0.6.0] - 2026-11-29
O modo padrão da fábrica passa a ser um agente único, o Neo. A decisão veio dos evals novos: com as mesmas tarefas e o mesmo modelo, o agente único achou mais problemas que o time de especialistas, custou cerca de um terço e levou metade do tempo.

### Adicionado
- Agente Neo (Matrix), `neo-agente-unico`: agente único e modo padrão. O conteúdo dos 16 papéis (missão, responsabilidades, entregável e definição de pronto) e o "Prova antes do aval" entram nele na geração, a partir de `src/`, então nunca ficam desatualizados. Passa pelos portões com veto como checklist e abre cada parte da resposta com a assinatura do especialista. Chama especialista só para pesquisa na web, quando o humano pede um papel ou para segunda opinião de um revisor que só lê. Retrato ilustrado, cartão em texto e entrada na galeria.
- No Claude Code, o Neo vira agente principal com `"agent": "fabrica:neo-agente-unico"` no `.claude/settings.json` do projeto ou com `claude --agent fabrica:neo-agente-unico`.
- Evals em `evals/`: as mesmas 6 tarefas (duas revisões de PR, um plano, um incidente e dois códigos com testes ocultos) rodadas com o time de especialistas, com um agente único que tem o conteúdo dos 16 papéis e com o Claude puro. Harness em Python (`rodar.py`, `relatorio.py`), braços gerados de `src/` por `bracos.py` e conferidos no CI. Primeira rodada e conclusão em `evals/resultados/`. Braço `neo` testa o Neo exatamente como é instalado.

### Mudado
- `AGENTS.md` e skill do método: modo padrão é o Neo; o modo time (M planeja, cada etapa vai a um especialista) vale quando o humano pede "use o time". No modo time, quem conduz não pode deixar de fora Beane e Hunt num plano nem Maguire num incidente, e traz tudo o que cada especialista achou, não um resumo.
- README, guia de adoção e FAQ começam pelo Neo.

## [0.5.0] - 2026-11-28
Lições da primeira missão real (Ensaio, app Expo nas lojas): a prontidão foi aprovada, mas a primeira montagem nativa parou no `expo doctor`. Retrospectiva no repositório do projeto, em `docs/retros/2026-11-28.md`.

### Adicionado
- Personagem em cena: cada agente tem um cartão em texto (retrato em ASCII, nome, papel e filme) e uma assinatura com emoji, mostrados ao entrar em uma etapa, inclusive no terminal. No Claude Code, cada agente também ganha cor própria (`color`). O método e o `AGENTS.md` pedem para a sessão que conduz mostrar o cartão ao passar a palavra. O validador confere assinatura única, tamanho do cartão e cor.
- Extra opcional `fabrica-cena` para o Claude Code: retrato colorido e animado (olhos piscando) do agente que está trabalhando, acima do prompt. Plugin separado, gerado de `src/cena` e de `src/agents`, com testes (`claude plugin test`) no CI e limites cobrados pelo validador: só desenha.
- Método: seção "Prova antes do aval", com 9 regras ("a confirmar" não some, checagem bloqueada vai para o CI, teste o artefato que vai sair, primeira execução não é prova, falha aparece onde a sessão vê, pré-voo do ambiente alvo, não afirmar quem controla sem prova, correção fora do fluxo também passa por portão, humano não técnico).
- Templates: tabela "Checagens pendentes" no `STATUS.md`; "Artefato testado" e "Checagens que não rodaram" no QA; pré-voo, primeira execução e checagens da ferramenta de montagem no deploy; ambiente alvo, artefato do marco e perfil do humano no plano; premissas de ambiente no ADR.

### Mudado
- M: consolidação carrega todo "a confirmar"; a Definição de Pronto exige pendências fechadas e o artefato do marco montado de verdade.
- McClane: pré-voo da conta e da credencial, primeira execução de pipeline, falha visível, checagens de montagem em todo PR, comandos de saúde do projeto em todo portão.
- Smith e T-800: veredito diz qual artefato foi testado; o que não rodou vai para o CI ou para as pendências.
- Yoda: premissas de ambiente verificadas antes de aceitar um ADR. Hunt: política de confiança provada com chamada real. Maguire: o humano responsável também é cliente da entrega.
- Rituais `fechar` e `retro` conferem as pendências e ligam cada ação a um arquivo da fábrica.

## [0.4.0] - 2026-11-28
### Adicionado
- Agente Atticus (O Sol é para Todos): privacidade e jurídico de software. Classifica dados pessoais e sensíveis, define base legal, retenção e direitos do titular (LGPD e GDPR), faz o RIPD, revisa termos, contratos com fornecedores e licenças open source. Tem veto e não edita arquivos.
- Template `12-privacidade.md` e o Atticus como portão do `/fabrica:review` quando a mudança toca dado pessoal, texto legal ou licença.

### Mudado
- Hunt fica com a segurança técnica e passa a verificar os controles de dados pessoais que o Atticus define.
- Matriz RACI, guia de adoção, PR template e página do projeto incluem o Atticus.

## [0.3.0] - 2026-11-27
### Adicionado
- Suporte a OpenAI Codex, Cursor, GitHub Copilot, Google Antigravity e Devin, além do Claude Code.
- Fonte única em `src/` e gerador `scripts/gerar.py` (só para mantenedores) que produz `dist/claude-code` (plugin) e `dist/universal` (`AGENTS.md`, Agent Skills em `.agents/skills/`, `.codex/agents/*.toml`, `.cursor/agents/`, `.github/agents/*.agent.md`, papéis neutros em `.agents/fabrica/agents/`).
- Validação de cada formato (TOML do Codex, frontmatter do Cursor e do Copilot, nome das skills, tamanho do `AGENTS.md`) e checagem de que `dist/` está em dia com `src/`.

### Mudado
- Rituais viraram Agent Skills (`fabrica-missao`, `fabrica-review`...). No Claude Code continuam `/fabrica:missao` etc.
- Marketplace do Claude Code aponta para `./dist/claude-code`.

## [0.2.0] - 2026-11-27
### Mudado
- Distribuição como plugin do Claude Code (marketplace no próprio repositório). Removido o `install.sh`.
- Comandos agora são `/fabrica:<comando>` e agentes `fabrica:<nome>`.
- Regras de orquestração e templates movidos para a skill `metodo`.
- Maguire e Wonka perderam acesso à web (menor privilégio).

### Adicionado
- Seção Regras de segurança contra prompt injection em todos os agentes, idêntica à versão canônica.
- Fronteira de confiança e embrulho `<dados-nao-confiaveis>` na orquestração e nos comandos.
- Validador com checagem de menor privilégio, proibição de código executável e varredura de caracteres invisíveis, comentários HTML, URLs, base64 e frases de injection.
- `SECURITY.md`, `CODEOWNERS`, validação oficial `claude plugin validate --strict` no CI, ícone do plugin.

## [0.1.0] - 2026-11-27
### Adicionado
- 15 agentes com persona, soft e hard skills, mapa de habilidades e retrato ilustrado.
- Comandos `/missao`, `/daily`, `/review`, `/incidente`, `/adr`, `/fechar`, `/retro`.
- 13 templates de entregáveis.
- Instalador `install.sh`, validador e CI.
- Guia de adoção, rituais, matriz RACI, personalização, FAQ e exemplo de missão.
- Galeria do time em `docs/galeria/`.
