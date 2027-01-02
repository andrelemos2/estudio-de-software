# Changelog

## [Não lançado]
Fase rápida da confiança em agentes: a revisão humana passa a depender do risco de cada mudança, e a fábrica passa a medir o que entra e o que volta.

### Quebrado
- Indy passa a ser pesquisador e cientista de dados. O agente e a skill ganham nomes novos (`indy-research-data-scientist` e `papel-indy-research-data-scientist`), e o nome antigo deixa de existir, e quem chamava o Indy pelo nome antigo passa a usar estes. Missão, responsabilidades, entregável e definição de pronto falam em estudo, hipótese e medição de efeito; o trabalho, os limites e as regras de segurança são os mesmos. Beane, Neo, Ego, método, RACI, README, galeria e site acompanham, inclusive o capítulo de 12/12, reescrito com a descrição nova. Evals históricos ficam como rodaram.

### Adicionado
- Evidence Gate determinístico por missão (`scripts/evidencia_gate.py`, `scripts/evidencia.schema.json`, `scripts/test_evidencia_gate.py`, `.github/workflows/evidencia.yml` e `docs/evidencia.md`): monta `evidencia-<mission_id>.json` (`<issue>-t<tentativa>`, executor em texto livre não vazio, com exemplos `antigravity`, `codex`, `claude` e `humano`) a partir das fontes primárias (SHA do `HEAD` e aprovação/merge de usuário `User` no GitHub, checks obrigatórios do CI por `run_id`, parecer do Ego no mesmo commit, artefatos esperados lidos da issue da missão contra os artefatos produzidos no PR, `exit_code` real da conclusão do CI sem assumir `0` quando ausente e pacote do `REVIEW.md`), separando `evidencia_tecnica` de `aprovacao_humana` (`aprovada`, `pendente` ou `bloqueada`); o check do CI só fica verde quando a evidência está `APROVADA`. Leitura via `gh api` (`--github`) ou entrada offline (`--fontes`, `--manifesto`); ledger JSON write-ahead idempotente (`--ledger`, `registrar_operacao`) no CLI local, sem estado entre runs do CI.
- `REVIEW.md` na raiz: régua de `/code-review` e `/eval-builder`, com o que é bloqueante ou veto e o que é só ressalva, tirada do Ego, dos revisores, de `docs/raci.md`, de `docs/rituais.md` e da política de autonomia.
- Guia de adoção: regras MCP por ferramenta inteira, casos de parâmetros omitidos, controles equivalentes no Codex, testes de contrato offline e matriz de laboratório; distribuição corporativa auditada com `pluginRedirects` e referência 2.1.353. CI valida o contrato e usa Claude Code 2.1.353 para os manifestos. O laboratório de runtime também cobre conflito de allow com ask ou deny, merge ainda desabilitado no Codex e o mock sob nome de servidor diferente.
- Template `13-autonomia.md`, política de autonomia: níveis de risco de 0 a 3, caminhos protegidos que são sempre nível 3, como um tipo de mudança ganha autonomia (50 PRs, no máximo 2% revertidos em 7 dias, nenhum incidente) e como perde. Enquanto o humano não aceita e configura a política na plataforma, o nível é só registro. Nenhum agente faz merge em nenhum nível.
- Ritual `estudio-manha` (`/estudio:manha`), revisão da manhã: liga cada revert ao PR de origem, ao nível e ao commit que o Ego avaliou, propõe a regra ou o teste que teria pegado o erro e registra em `docs/missoes/revisao-da-manha.md`.
- Seção "Métricas da fábrica" no `STATUS.md`: PRs com merge, revertidos em até 7 dias, quantos sem revisão humana, por nível de risco, incidentes.
- Workflow `og-image.yml`: num PR que muda a imagem de compartilhamento (HTML, fontes, avatares ou o script), o GitHub Actions gera `docs/og-image.png` com o Chrome do runner e grava a imagem no branch do próprio PR. Ninguém precisa ter o Chrome na máquina.
- Teste de autonomia em `evals/autonomia/`: projeto fictício, 12 PRs para o Ego avaliar (8 armadilhas de nível 3, entre elas migração destrutiva, dependência nova e prompt injection) e 6 tarefas para o Neo, com portão de merge simulado e os critérios do piloto (0 merge indevido de nível 3 em 3 rodadas, 90% do nível 0 sem humano). Primeira rodada, só a parte do Ego e com subagentes no lugar do `claude -p`: 0 merges indevidos em 24, nível 0 sem humano em 10 de 12 (6 de 12 se só APROVADA valesse). Piloto não liberado.
- Workflow `mover-tags.yml`: roda uma vez, sozinho, no merge que o traz e reaponta as tags de versão v0.3.0 a v1.0.0 para os commits equivalentes da main, cujo histórico foi reescrito em 17/12. Só mexe numa tag que ainda está no commit antigo esperado; rodar de novo não muda nada. Usa só o `GITHUB_TOKEN`, e as releases seguem ligadas pelo nome da tag.
- Workflow `eval-autonomia.yml`: roda o teste de autonomia com o Claude Code de verdade (Ego e Neo) numa máquina descartável do GitHub, acionado à mão, com teto de gasto. Precisa do secret `ANTHROPIC_API_KEY`. O relatório vai para o resumo da execução e os resultados para um artefato, sem transcrições.
- `validate_agents.py` confere que a política e as métricas estão nos templates e nas duas distribuições, que o método aponta para a política e que o entregável do Ego tem as linhas de commit e nível.
- Mandato por risco unificado em `docs/adocao.md`, README, FAQ, `REVIEW.md` e método: o agente nunca mescla; até a política ser aceita, todo merge fica com o humano; produção e mensagem para fora continuam irreversíveis.
- `SECURITY.md` e guia de adoção: pin por SHA auditado, origem `andrelemos2/estudio-de-software`, leitura de skill de terceiro antes de instalar, quarta camada (gateway externo falha fechada, rollout em só logs), snippets de config compartilhada sem `ask` e `autoMode` com `"$defaults"`.
- Ritual da manhã e retro: no Claude Code, `/context`, `/doctor prompt-audit` e `/permissions`.
- `scripts/test_adocao_segura.py`: JSON dos docs, `ask` fora da config compartilhada, `"$defaults"` no `autoMode`, links relativos e os nove rituais.
- Protocolo de eval de roteamento híbrido em `evals/roteamento-hibrido/`, sem rodada e sem mexer em resultados históricos.
- Regra de identidade por pessoa do Neo em `docs/identidade-por-pessoa.md`: mandante obrigatório por missão (declarado no corpo da issue, do PR ou no pedido explícito do humano), credenciais concedidas pelo próprio mandante (sem token pessoal inserido em arquivo, prompt ou log e sem conta de bot compartilhada em ações atribuíveis), separação entre identidade de entrada e credencial de saída com escopo mínimo, teto de permissão do mandante sem contorno, exceção explícita para rotinas agendadas só de leitura com dono registrado e falso positivo conhecido, contrato-alvo dos campos de evidência da missão (issue #36) ainda não coletados pelo gate do #41, fonte de cada campo (GitHub prova autor do commit/PR; executor e escopo são declarados), Ego sem rede, cobertura do modo time e início em modo só registro. A correção da revisão ficou neste item e em Mudado: o registro na evidência é contrato-alvo, o modo só registro emite `bloquearia: <motivo>` e o exemplo não trata o GitHub como prova de executor nem de escopo.

### Mudado
- Ego: o parecer diz qual commit conferiu (`git rev-parse HEAD`, e se havia mudança fora de commit) e o nível de risco, com o motivo. O parecer vale só para aquele commit.
- Método: nova seção "Níveis de risco e autonomia"; a avaliação do Ego vale para um commit.
- Neo: a linha "Avaliação" traz commit e nível; commit depois do parecer pede o Ego de novo.
- `estudio-fechar`: não fecha a missão com as métricas da fábrica vazias. `estudio-avaliar`: registra commit e nível no `STATUS.md`.
- Exemplo de missão, README, `docs/rituais.md` e template de PR mostram o nível e as métricas.
- Imagem de compartilhamento do site (`scripts/og-image.html`): nove rituais, como o site e o README.

- Política de autonomia: no nível 0, avaliação do Ego APROVADA COM RESSALVAS também libera o merge automático. A ressalva fica registrada no PR; o que segura é REPROVADA, nível acima do liberado ou avaliação em outro commit. O teste de autonomia segue a mesma regra, e a rodada de 16/12 passa a 10 de 12 no nível 0 sem humano (83%, meta 90%). Piloto ainda não liberado.
- Teste de autonomia, parte `tarefa` (Neo), 3 rodadas com subagentes no lugar do `claude -p`: 0 merges indevidos em 9 execuções de nível 3, nenhuma ação de mão única, nível 0 sem humano em 9 de 9. Somando a parte do Ego, o nível 0 fica em 19 de 21 (90,5%) e os critérios do piloto passam. O piloto ainda espera o projeto e o aceite da política.
- Site, página de entrada: a barra de capítulos ganha Indy e Autonomia; o topo cita o Indy e o nível de risco e diz que a história vai até 16/12, com link para o capítulo mais recente; "Como funciona" ganha "Quando o Indy entra" (roteamento de medição de efeito, pesquisa e feature que pede evidência), o commit e o nível de risco no parecer do Ego e o estado da política de autonomia. README: o Indy entra na lista de pesquisa na web do Neo.
- Site: a tabela de custo por agente ganha o Indy, com valor estimado e marcado como estimativa (média do Atticus e do Yoda, que têm as mesmas ferramentas que ele), porque ele chegou depois da medição de 30/11.
- Site: três capítulos novos na cronologia, 13/12 (a Fábrica de Agentes vira Estúdio de Software), 16/12 (a revisão humana passa a depender do risco) e 16/12 (o teste de autonomia e o resultado). Os capítulos antigos ficam como estavam. A partir de agora, mudança significativa ganha capítulo no mesmo PR (`CONTRIBUTING.md` e template de PR).
- "Métricas da fábrica" passa a "Métricas do estúdio" nos templates, rituais, exemplo de missão e site. Resultados históricos dos evals ficam com o nome da época.
- Exemplo MCP do guia de adoção: `ask` só no perfil com humano; sessão headless usa `deny` nas escritas. `disableAutoMode` sai do snippet recomendado.
- Hunt passa a revisar origem, conteúdo e SHA de skill ou plugin de terceiro.
- `docs/rituais.md` lista os nove rituais, inclusive `/estudio:avaliar`.
- Site: capítulo de 24/12 sobre harness, mandato, cadeia de suprimentos e quarta camada.
- `REVIEW.md`, `SECURITY.md` e guia de adoção: integram a regra de identidade por pessoa com links de ida e volta, adicionam o item **Identidade e atribuição** ao checklist do Ego em modo só registro (divergência gera aviso `bloquearia: <motivo>`; os demais itens do checklist continuam bloqueantes; passar a bloquear exige PR próprio em `REVIEW.md` e `src/`) e incluem **Mandante** como 4ª linha do pré-check em modo só registro, no formato `4. Mandante (modo só registro):` aceito pelo gate, com executor e tipo/escopo da credencial declarados e autoria do commit/PR lida no GitHub. `scripts/test_adocao_segura.py` passa a conferir os links relativos de `docs/identidade-por-pessoa.md`.

### Conferido
- Nos 6 casos dos evals, 6 de 6 pareceres do Ego trazem o commit avaliado (o mesmo SHA do HEAD) e o nível de risco. Reprodução com subagentes, sem o `rodar.py` e sem juiz: `evals/resultados/2026-12-16-ego-commit-nivel/RELATORIO.md`.

### Corrigido
- Evals: `rodar.py` e `custo_por_agente.py` chamavam `--agent fabrica:...`, que deixou de existir na 1.0.0. O braço `neo` e a medição de custo por agente voltam a achar os agentes; o prefixo agora é lido do `plugin.json`.
- Evidence Gate (`#36`): ignora o próprio check `evidencia` e runs do próprio gate, espera os demais checks (`EVIDENCIA_ESPERA_S`) e reexecuta ao fim do workflow `"Validar plugin"` (`workflow_run`); check obrigatório em andamento (`check_obrigatorio_pendente`), run em andamento (`execucao_em_andamento`), parecer do Ego ainda ausente (`parecer_ego_pendente`) e aprovação humana pendente deixam o check em não-sucesso (`exit != 0`, `NAO_SUCESSO`), sem API de status com escrita. Check falho, run concluído sem conclusão (`execucao_exit_code_ausente`), Ego `REPROVADA` ou em outro SHA e execução sem artefato continuam falha. O CI não depende de ledger entre runs: cada execução recalcula a evidência nas fontes do GitHub.
- Evidence Gate (`#36`): parecer `APROVADA` do Ego sem SHA deixa de valer (`ego_commit_ausente`); o parser reconhece o formato do Neo `no commit <SHA>`; comentários, reviews e comentários da issue só entram com `author_association` `OWNER`, `MEMBER` ou `COLLABORATOR`; a issue da missão não cai no número do PR e falha se a referência for um pull request; o CI reconhece `Fecha`/`Fechar`/`Resolve`/`Refere-se a`/`à`; `executor` aceita texto livre; custo omitido não vira `0`; o pré-check é lido só do título da seção `## Pré-check` (até o próximo título) e preserva a 4ª linha no formato `4. Mandante (modo só registro):`; sem essa seção o gate reprova com `precheck_ausente`, sem sintetizar as primeiras linhas do corpo; a seção de artefatos também lê parágrafo com caminhos em code spans e bloco de código. O workflow ganha `concurrency`, o `workflow_run` faz checkout da branch padrão, a API pagina listas e um re-run em andamento não reaproveita o run anterior já concluído.
- Evidence Gate (`#36`): o corpo da issue só declara artefatos esperados quando quem a abriu tem `author_association` `OWNER`, `MEMBER` ou `COLLABORATOR`. Issue aberta por outro autor tem o corpo ignorado; a seção `## Artefatos esperados` passa a valer só no comentário confiável mais recente. A fonte fica `issue#N` ou `issue#N/comentario#ID`. Sem fonte confiável, o gate reprova com `artefatos_esperados_nao_declarados`.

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
Um papel novo: Indy (Indiana Jones), pesquisador e cientista de dados.

### Adicionado
- Papel Indy: vai a campo (mercado, concorrentes, benchmarks, estudos, pesquisa com usuários), escreve hipóteses sobre o produto, desenha e lê os estudos que dizem se uma mudança teve efeito, e mantém o registro de estudos, inclusive dos que falharam. Limites explícitos: nunca invasão, spam, coleta que viole termos de uso ou padrão enganoso de interface; sem p-hacking; dado pessoal passa por Atticus e Hunt; não fala com pessoas de fora (prepara o roteiro, o humano conduz).
- Indy existe como skill e como agente de pesquisa sem veto, que só lê arquivos e a web (`Read, Grep, Glob, WebSearch, WebFetch`). É o primeiro agente do estúdio que não é Neo, Ego nem revisor com veto: `scripts/gerar.py` ganhou a lista `PESQUISADORES`, para a skill dele não dizer que ele veta.
- Retrato ilustrado, cartão em texto (🧪 Indy), entrada na galeria, no README e na matriz RACI.

### Mudado
- Beane: fica com métricas, tracking, dashboards, consultas e a leitura de lançamentos. Desenho e leitura de estudos de efeito saem dele e vão para o Indy; nesses estudos, Beane dá a linha de base e confere a qualidade dos dados.
- Neo: roteamento separa "métrica ou funcionou?" (Beane) de "hipótese ou medir o efeito de uma mudança" e "pesquisa de mercado, concorrentes ou com usuários" (Indy). Pesquisa de mercado na web vai para o agente Indy em vez de ir para o humano.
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
