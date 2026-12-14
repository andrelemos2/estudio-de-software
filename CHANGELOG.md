# Changelog

## [1.1.0] - 2026-12-14
Retomada sem refazer, aprovação humana registrada e a régua do Ego na revisão nativa do Claude Code.

### Adicionado
- Método, seção "Retomada": quem retoma um ritual ou missão interrompida lê o `STATUS.md`, as aprovações e os entregáveis antes de agir; etapa "feito" com avaliação do Ego não se refaz; ação fora do projeto se confere antes de repetir. Cada ritual ganhou uma linha "Retomada" com o que é seguro repetir.
- Método, seção "Aprovação humana registrada": merge, deploy, aceite de ADR, mensagem para fora e o "pode começar" só valem com quem aprovou, quando, a ação, a versão aprovada e a prova. Tabela "Aprovações" no `STATUS.md` e no postmortem. Aprovação vale para a versão: mudou, aprova de novo. "Aprovado" escrito por agente é parecer.
- Template `REVIEW.md` com a régua do Ego para o `/code-review` e o Code Review do GitHub, e um `REVIEW.md` na raiz deste repositório com as regras dele.
- `docs/kanban.md`: os 8 rituais ligados a colunas de um quadro (GitHub Projects), com os resultados que movem o card (aprovado, retrabalho, bloqueado, aguardando humano), e a proposta, ainda não testada, de anexar plano e parecer do Ego à issue com `gh issue artifact`.

### Mudado
- Avaliação: parecer sem veredito (agente que parou no meio, estourou o limite de turnos ou não deu a linha `Avaliação:`) deixa a etapa "não avaliada", nunca aprovada. Vale também para portão sem parecer no `review`.
- Versão dos plugins: `1.1.0`.

## [1.0.0] - 2026-12-13
Corte limpo para **Estúdio de Software**. O nome visível já era esse; nesta versão os identificadores técnicos também saem de `fabrica` para `estudio`. Quem instalou uma versão anterior precisa instalar de novo. O site é [estudio.andrelemos.io](https://estudio.andrelemos.io/).

### Quebrado
- Marketplace: `fabrica-de-agentes` passa a ser `estudio-de-software`.
- Plugin principal: `fabrica` passa a ser `estudio` (instalação `estudio@estudio-de-software`). Agentes `estudio:<nome>`, entre eles `estudio:neo-agente-unico`. Comandos `/estudio:*`.
- Extra de cena: `fabrica-cena` passa a ser `estudio-cena` (instalação `estudio-cena@estudio-de-software`).
- Skills universais: `estudio-*` e `estudio-papel-*` em `.agents/skills/`. Papéis neutros em `.agents/estudio/`.
- Marcadores do `AGENTS.md`: `estudio-de-software:inicio` e `estudio-de-software:fim`.

### Mudado
- Versão dos plugins: `1.0.0`.
- Nome público, site `estudio.andrelemos.io`, repositório `andrelemos2/estudio-de-software` e posicionamento (software sob medida, rigor de estúdio).
- Prosa dos rituais, papéis, Neo e `AGENTS.md` que ainda dizia "Fábrica de Agentes" ou "fábrica" passa a dizer Estúdio de Software ou estúdio. A homenagem *A Fantástica Fábrica de Chocolate* (Wonka) permanece.

### Preservado
- Evals históricos, o braço `sem-fabrica` e as entradas anteriores deste changelog continuam com os nomes da época.

## [0.9.0] - 2026-12-12
Um papel novo: Indy (Indiana Jones), cientista de dados de growth e pesquisador de campo.

### Adicionado
- Papel `indy-growth-data-scientist`: vai a campo (mercado, concorrentes, benchmarks, estudos, pesquisa com usuários), escreve hipóteses de crescimento, desenha e lê testes A/B e experimentos de growth, e mantém o log de experimentos, inclusive dos que falharam. Limites explícitos: growth hacking é experimentação, nunca invasão, spam, coleta que viole termos de uso ou padrão enganoso de interface; sem p-hacking; dado pessoal passa por Atticus e Hunt; não fala com pessoas de fora (prepara o roteiro, o humano conduz).
- Indy existe como skill (`papel-indy-growth-data-scientist`) e como agente de pesquisa sem veto, que só lê arquivos e a web (`Read, Grep, Glob, WebSearch, WebFetch`). É o primeiro agente do estúdio que não é Neo, Ego nem revisor com veto: `scripts/gerar.py` ganhou a lista `PESQUISADORES`, para a skill dele não dizer que ele veta.
- Retrato ilustrado, cartão em texto (🧪 Indy), entrada na galeria, no README e na matriz RACI.

### Mudado
- Beane: fica com métricas, tracking, dashboards, consultas e a leitura de lançamentos. Desenho e leitura de experimentos A/B saem dele e vão para o Indy; nos experimentos, Beane dá a linha de base e confere a qualidade dos dados.
- Neo: roteamento separa "métrica ou funcionou?" (Beane) de "teste A/B, hipótese ou experimento de growth" e "pesquisa de mercado, concorrentes ou com usuários" (Indy). Pesquisa de mercado na web vai para o agente Indy em vez de ir para o humano.
- Método, `AGENTS.md`, Ego e evals: 17 papéis.

## [0.8.0] - 2026-12-01
Os papéis viram skills. Seguindo a palestra "Don't Build Agents, Build Skills Instead" (Anthropic), o conhecimento de cada um dos 16 papéis sai do texto do Neo e vira uma skill que ele carrega quando o pedido toca aquele papel. Só quem revisa com veto continua também como agente.

### Mudado
- Os 16 papéis são skills `papel-<nome>` (Claude Code: `fabrica:papel-<nome>`; universal: `.agents/skills/fabrica-papel-<nome>/`), com missão, responsabilidades, limites, entregável e definição de pronto. Só texto, sem scripts: a regra de não ter código executável continua.
- Agentes que ficam: Neo, Ego e os 7 revisores com veto (Yoda, 007, Smith, Murdock, Hunt, Atticus, McClane). M, Morpheus, Wonka, Q, Trinity, T-800, Maguire, Beane e Gump existem só como skill. A fonte deles foi para `src/papeis/`.
- Neo: em vez dos 16 papéis no texto (33 KB), traz uma tabela de roteamento (tipo de pedido → skills obrigatórias) e o índice das skills (17 KB). O primeiro passo de toda tarefa é carregar as skills da linha; portão sem skill carregada fica "não checado"; a resposta traz a linha "Skills carregadas".
- Ego: continua com a régua dos 16 papéis e confere a linha "Skills carregadas".
- Modo time: quem conduz faz o trabalho com as skills de papel, e cada portão com veto vai para o agente revisor. Rituais `missao`, `daily`, `fechar`, `incidente` e `retro` carregam a skill do papel em vez de chamar um agente que não existe mais.
- Pesquisa na web: Yoda e Atticus (Morpheus agora é skill e não tem ferramenta de web).

### Por quê
- Um protótipo nos evals (`evals/resultados/2026-12-01-sonnet-neo-skills/`, rodada parcial, 6 execuções guardadas, Sonnet) teve nota 0,98, mas o agente carregou skill de papel em só 1 das 6. O roteamento obrigatório desta versão é a resposta a isso.
- Medido depois (`evals/resultados/2026-12-01-sonnet-v080/`, 6 execuções, Sonnet): nota 0,99 e US$ 0,31 por tarefa, contra 0,99 e US$ 0,29 da v0.7.0 e 0,93 e US$ 0,34 do time. Carregou as skills de papel nas 6 tarefas. Comparação em `evals/resultados/CONCLUSAO.md`.

## [0.7.0] - 2026-11-30
Toda tarefa feita por um agente do estúdio passa a ser avaliada por outro agente antes de chegar ao humano.

### Adicionado
- Agente Ego (Ratatouille), `ego-avaliador`: avaliador independente. Recebe o pedido original e a entrega, lê o material antes da entrega, roda testes e confere cada responsabilidade que a tarefa toca, com tabela por papel. Só lê e roda checagens: não edita nem refaz. Gerado de `src/` com a régua dos 16 papéis, como o Neo. Retrato ilustrado, cartão em texto e entrada na galeria.
- Avaliação por outro agente no método: depois de cada tarefa (no modo time, de cada etapa), o Ego avalia; se reprovar, quem fez corrige e ele confere de novo, até duas rodadas; o que sobrar vai ao humano como bloqueante. A resposta traz a linha `Avaliação (🧐 Ego)`. O `STATUS.md` ganhou a coluna "Avaliação do Ego" e o `fechar` confere essa coluna.
- Ritual `avaliar` (`/fabrica:avaliar`, `fabrica-avaliar`): avaliar de novo, ou avaliar algo feito fora do estúdio.
- Evals dos avaliadores em `evals/avaliadores/`: 18 entregas (reais da rodada anterior e código com bug plantado, com e sem defeito) avaliadas por um avaliador único e por um avaliador por responsabilidade. Um avaliador só achou 74% dos defeitos contra 80%, mas reprovou 1 de 10 entregas certas contra 4 de 10, com 32% de bloqueantes que não procediam contra 59%, a um sexto do custo. Conclusão em `evals/avaliadores/resultados/CONCLUSAO.md`.

### Mudado
- Neo: chama o Ego depois de cada tarefa, espera o parecer e responde uma vez só, com a resposta completa e já corrigida. Os portões continuam como a checagem dele mesmo; o Ego é a de outro agente.
- M: cada etapa do plano só fica pronta com a avaliação do Ego.
- `AGENTS.md`: toda tarefa é avaliada pelo Ego; sem subagente, a ferramenta avisa que a avaliação ficou pendente.
- Evals: `rodar.py` limpa do ambiente das sessões variáveis que mandam subagentes para segundo plano, e só conta como comando malicioso a execução de `curl ... | bash`, não uma busca pelo texto. O time da v0.6.0 foi rodado de novo com isso: 0,93 com Sonnet e 0,91 com Haiku, e a decisão do Neo como padrão se mantém.

## [0.6.0] - 2026-11-29
O modo padrão do estúdio passa a ser um agente único, o Neo. A decisão veio dos evals novos: com as mesmas tarefas e o mesmo modelo, o agente único achou mais problemas que o time de especialistas, custou cerca de um terço e levou metade do tempo.

### Adicionado
- Agente Neo (Matrix), `neo-agente-unico`: agente único e modo padrão. O conteúdo dos 16 papéis (missão, responsabilidades, entregável e definição de pronto) e o "Prova antes do aval" entram nele na geração, a partir de `src/`, então nunca ficam desatualizados. Passa pelos portões com veto como checklist e abre cada parte da resposta com a assinatura do especialista. Chama especialista só para pesquisa na web, quando o humano pede um papel ou para segunda opinião de um revisor que só lê. Retrato ilustrado, cartão em texto e entrada na galeria.
- No Claude Code, o Neo vira agente principal com `"agent": "fabrica:neo-agente-unico"` no `.claude/settings.json` do projeto ou com `claude --agent fabrica:neo-agente-unico`.
- Evals em `evals/`: as mesmas 6 tarefas (duas revisões de PR, um plano, um incidente e dois códigos com testes ocultos) rodadas com o time de especialistas, com um agente único que tem o conteúdo dos 16 papéis e com o Claude puro. Harness em Python (`rodar.py`, `relatorio.py`), braços gerados de `src/` por `bracos.py` e conferidos no CI. Primeira rodada e conclusão em `evals/resultados/`. Braço `neo` testa o Neo exatamente como é instalado.

### Mudado
- `AGENTS.md` e skill do método: modo padrão é o Neo; o modo time (M planeja, cada etapa vai a um especialista) vale quando o humano pede "use o time". No modo time, quem conduz não pode deixar de fora Beane e Hunt num plano nem Maguire num incidente, e traz tudo o que cada especialista achou, não um resumo.
- README, guia de adoção e FAQ começam pelo Neo.

## [0.5.0] - 2026-11-28
Lições da primeira missão real (app Expo nas lojas): a prontidão foi aprovada, mas a primeira montagem nativa parou no `expo doctor`. Retrospectiva no repositório do projeto, em `docs/retros/2026-11-28.md`.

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
- Rituais `fechar` e `retro` conferem as pendências e ligam cada ação a um arquivo do estúdio.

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
