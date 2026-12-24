# Contribuindo

Obrigado por querer melhorar o Estúdio de Software.

## Tipos de contribuição
- **Agente novo:** abra uma issue com o template "Proposta de agente novo" antes do PR, para discutir papel e limites.
- **Melhoria de agente ou comando:** PR direto, explicando o comportamento antes e depois.
- **Tradução:** crie `src/i18n/<idioma>/` com a mesma estrutura de `src/`.
- **Ferramenta nova:** adicione um formato em `scripts/gerar.py` e a checagem dele em `scripts/validate_agents.py`, com link para a documentação oficial da ferramenta.
- **Exemplos reais:** missões anonimizadas em `examples/` ajudam muito.

## Regras
1. Todo agente segue a anatomia de [docs/personalizar.md](docs/personalizar.md).
2. Todo agente diz o que não faz e com quem faz handoff.
3. Revisores não ganham ferramentas de edição.
4. Nomes de filmes são homenagem: nada de imagens, falas longas ou marcas dos filmes. Retratos são ilustrações originais.
5. `python3 scripts/validate_agents.py` e `claude plugin validate . --strict` precisam passar.
6. Nada de hooks, servidores MCP, binários ou scripts executados pelo plugin. PRs que adicionem isso serão recusados.
7. Mudanças em `src/`, `dist/`, `scripts/` e `.claude-plugin/` exigem revisão de um mantenedor (CODEOWNERS).
8. Atualize o `CHANGELOG.md`.
9. Mudança significativa ganha um capítulo novo na cronologia do site (`docs/index.html`), no mesmo PR, no tom e no formato dos capítulos que já existem. Os capítulos antigos não são apagados nem reescritos: a cronologia conta a história do estúdio.

## Onde editar
Edite só `src/` (agentes, skills, `AGENTS.estudio.md`). Nunca edite `dist/` à mão: rode `python3 scripts/gerar.py`. O CI falha se `dist/` não bater com `src/`.

## Teste local
```bash
python3 scripts/gerar.py
python3 scripts/validate_agents.py
python3 scripts/test_permissoes_mcp.py -v
python3 scripts/test_adocao_segura.py -v
claude plugin validate . --strict
claude plugin validate dist/claude-code --strict
```

Ao participar, você concorda com o [Código de Conduta](CODE_OF_CONDUCT.md).
