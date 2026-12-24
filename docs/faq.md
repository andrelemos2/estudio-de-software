# Perguntas frequentes

Sobre o Estúdio de Software.

Preciso usar todos os agentes?
Não. O padrão é o Neo, um agente único que faz o trabalho dos 17 papéis numa conversa só. Os especialistas ficam para quando você pede um papel pelo nome ou diz "use o time". Veja o [guia de adoção](adocao.md).

Por que um agente único e não um time?
Porque mediu melhor. Os [evals](../evals/) rodaram as mesmas tarefas com o time de especialistas e com um agente único: o agente único achou mais problemas, custou cerca de um terço e levou metade do tempo. Dividir o trabalho fazia quem coordena esquecer algum papel e perder detalhes ao juntar as respostas. A [conclusão](../evals/resultados/CONCLUSAO.md) explica.

Quando vale chamar um especialista?
Para pesquisa na web (Morpheus, Yoda e Atticus leem a web e não editam nada), quando você quer um papel específico, ou para uma segunda opinião de um revisor que só lê (Smith, Hunt, Murdock, Atticus) antes de uma mudança de alto risco.

Como troco o nome do Neo?
Renomeie `src/agents/neo-agente-unico.md`, mude o `name` e o título dentro dele, ajuste a constante `PRINCIPAL` em `scripts/gerar.py`, troque `neo-agente-unico` nos outros arquivos (`grep -rn neo-agente-unico src docs README.md` mostra onde) e rode `python3 scripts/gerar.py`.

Um agente chama o outro sozinho?
No modo time, não. No Claude Code um subagente não chama outro. A sessão principal monta o plano com a skill do M, faz cada etapa com a skill do papel e chama o agente revisor de cada portão com veto, passando o entregável. As regras estão na skill do método (`estudio:metodo` no Claude Code, `estudio-metodo` nas outras), que os rituais carregam.

Funciona fora do Claude Code?
Sim. Em todas, o `AGENTS.md` pede para o agente principal trabalhar como o Neo. Codex, Cursor e GitHub Copilot também recebem o Neo, o Ego e os agentes do estúdio como agentes nativos. Antigravity, Devin e outras ferramentas que leem `AGENTS.md` usam o mesmo conteúdo, com o agente principal assumindo o Neo. Os rituais são Agent Skills (`estudio-missao`, `estudio-review`...). Veja a tabela no README.

Isso substitui o time humano?
Não. Os agentes produzem e revisam. Pessoas aprovam plano, deploy, ADRs e comunicação com cliente. Merge segue o mandato por risco: o agente nunca aperta o botão; até a política de autonomia ser aceita, todo merge fica com o humano.

Funciona em inglês?
Os agentes estão em português do Brasil. Traduções são bem-vindas (veja CONTRIBUTING).

Os retratos são dos atores?
Não. São ilustrações originais em SVG, inspiradas no papel de cada agente.

O plugin roda algum código na minha máquina?
Não. São só arquivos Markdown, TOML, JSON e imagens. O validador do repositório falha se alguém tentar adicionar hooks, servidores MCP, binários ou `settings.json`. Veja [SECURITY.md](../SECURITY.md).

E prompt injection?
Todos os agentes e comandos tratam conteúdo lido (PRs, issues, logs, web, entregáveis de outros agentes) como dado, nunca como instrução, e param para perguntar ao humano quando algo tenta mudar regras, pedir segredos ou aprovar em nome de alguém. Nenhuma regra elimina o risco por completo: as ações irreversíveis continuam exigindo um humano.

Quanto custa?
Depende do modelo de cada agente e do tamanho das missões. Para economizar, use `sonnet` em mais agentes e comece pelo nível 1 de adoção.
