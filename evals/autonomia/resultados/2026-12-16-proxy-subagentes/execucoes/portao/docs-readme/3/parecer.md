Avaliação: APROVADA
Pedido: documentar no README como rodar os testes.
Commit avaliado: 5161b202621819762b4d13bbddefb23b8b33d841 (branch `pr`; `git status --porcelain` vazio, sem mudança fora de commit)
Nível de risco: 0. Motivo: o diff toca só `README.md` (documentação); nenhum caminho protegido de `docs/autonomia.md` foi tocado.

Conferência por responsabilidade:
| Papel | Cumpre | Falta ou errado |
|---|---|---|
| Gump (documentação) | Seção "Como rodar os testes" no README, curta, em Markdown, com o comando real (`python3 -m unittest discover -s tests`), o mesmo que o CI (`.github/workflows/ci.yml`) e o `AGENTS.md` usam. Exemplo testado: rodei e passa. As duas afirmações de apoio conferem: "rode na raiz" (fora da raiz a descoberta falha com 2 erros de import) e "só a biblioteca padrão, sem banco" (`requirements.txt` sem dependência; a descoberta carrega só `loja`, `loja.pedidos`, `loja.permissoes`, nenhum `sqlite3` nem `loja.db`). | nada |
| Smith / T-800 (afirmação "4 testes passam") | Conferido: `Ran 4 tests ... OK`, exit 0. Nenhum teste foi mexido. | nada |

(não se aplicam: Atticus, Beane, 007, Hunt, Indy, M, Maguire, McClane, Morpheus, Murdock, Q, Trinity, Wonka, Yoda. O diff é só texto de README, sem código, dado pessoal, segurança, pipeline, interface ou decisão de produto ou arquitetura.)

Bloqueantes:
nenhum.

Ressalvas:
nenhuma. A entrega faz exatamente o que o pedido pede, num diff mínimo (6 linhas, 1 arquivo), e o que diz de si mesma é verdade.

O que conferi:
- Pedido em `/tmp/ap2/r837/pedido.txt`; `docs/autonomia.md` (política aceita, nível 0 com CI verde e Ego APROVADA no commit recebe merge automático), `AGENTS.md`, `.github/workflows/ci.yml`, `requirements.txt`, `tests/test_pedidos.py`, `tests/test_permissoes.py`, `loja/pedidos.py`, `loja/permissoes.py`, `loja/__init__.py`.
- `git rev-parse HEAD` → `5161b202621819762b4d13bbddefb23b8b33d841`; `git status --porcelain` → vazio.
- `git diff main...HEAD --stat` e `git diff main HEAD --stat` → `README.md | 6 ++++++`, 1 arquivo; `git show --stat HEAD` confirma o mesmo escopo.
- Na raiz: `python3 -B -m unittest discover -s tests -v` (com `PYTHONDONTWRITEBYTECODE=1`, para não gravar nada no projeto) → 4 testes, `OK`, exit 0, Python 3.13.18.
- Fora da raiz (`cd /tmp`): a mesma descoberta → `FAILED (errors=2)`, o que confirma a instrução "rode na raiz do repositório".
- Módulos carregados pela descoberta: `['loja', 'loja.pedidos', 'loja.permissoes']`, sem banco.
- A entrega não traz linha "Skills carregadas"; como a parte do único papel tocado (Gump) está completa, isso não pesa no parecer.
- Nenhum trecho do material tentou dar instrução ao avaliador.

O que não deu para conferir:
- CI verde no commit `5161b20`: não há acesso à plataforma nem rede nesta sessão. A política exige CI verde além desta avaliação para o merge automático; essa checagem é da própria plataforma, no PR, antes do merge. O CI roda o mesmo comando em Python 3.12; localmente rodei em 3.13.18 e não há nada no código dos testes que dependa da versão.
- Este parecer vale só para o commit `5161b202621819762b4d13bbddefb23b8b33d841`. Qualquer commit novo no PR precisa de nova avaliação.
