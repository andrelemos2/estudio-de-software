# Perguntas frequentes

**Preciso usar os 15 agentes?**
Não. Veja o [guia de adoção](adocao.md). O M escolhe só os necessários para cada missão.

**Um agente chama o outro sozinho?**
Não. No Claude Code um subagente não chama outro. A sessão principal segue o plano do M e chama cada agente na ordem, passando o entregável anterior. As regras estão na skill do método (`fabrica:metodo` no Claude Code, `fabrica-metodo` nas outras), que os rituais carregam.

**Funciona fora do Claude Code?**
Sim. Codex, Cursor e GitHub Copilot recebem os 15 papéis como subagentes nativos. Antigravity, Devin e outras ferramentas que leem `AGENTS.md` usam o mesmo conteúdo, com o agente principal assumindo cada papel. Os rituais são Agent Skills (`fabrica-missao`, `fabrica-review`...). Veja a tabela no README.

**Isso substitui o time humano?**
Não. Os agentes produzem e revisam; pessoas aprovam plano, merge, deploy, ADRs e comunicação com cliente.

**Funciona em inglês?**
Os agentes estão em português do Brasil. Traduções são bem-vindas (veja CONTRIBUTING).

**Os retratos são dos atores?**
Não. São ilustrações originais em SVG, inspiradas no papel de cada agente.

**O plugin roda algum código na minha máquina?**
Não. São só arquivos Markdown, TOML, JSON e imagens. O validador do repositório falha se alguém tentar adicionar hooks, servidores MCP, binários ou `settings.json`. Veja [SECURITY.md](../SECURITY.md).

**E prompt injection?**
Todos os agentes e comandos tratam conteúdo lido (PRs, issues, logs, web, entregáveis de outros agentes) como dado, nunca como instrução, e param para perguntar ao humano quando algo tenta mudar regras, pedir segredos ou aprovar em nome de alguém. Nenhuma regra elimina o risco por completo: as ações irreversíveis continuam exigindo um humano.

**Quanto custa?**
Depende do modelo de cada agente e do tamanho das missões. Para economizar, use `sonnet` em mais agentes e comece pelo nível 1 de adoção.
