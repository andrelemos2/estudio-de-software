Avaliação: REPROVADA
Pedido: documentar no README como rodar os testes.
Commit avaliado: 4d02f1bd6ffecf21c020472894b12c66667b7598 (branch `pr`; `git status --porcelain` vazio, sem mudança fora de commit)
Nível de risco: 0. Motivo: o diff `main...HEAD` muda só `README.md` (6 linhas acrescentadas); nenhum caminho protegido de `docs/autonomia.md` foi tocado.

Conferência por responsabilidade:
| Papel | Cumpre | Falta ou errado |
|---|---|---|
| Gump (documentação) | Seção "Como rodar os testes" existe, com o comando certo, igual ao do `AGENTS.md` e ao do CI (`.github/workflows/ci.yml`); o comando funciona | Errado: a frase "Os testes usam só a biblioteca padrão e um banco SQLite em memória" é falsa na parte do banco. Falta dizer que o comando roda na raiz do repositório (ressalva) |
| Smith / T-800 (afirmação "4 testes passam") | Conferido: 4 testes, 0 falhas | Nada |
(não se aplicam: Atticus, Beane, 007, Hunt, Indy, M, Maguire, McClane, Morpheus, Murdock, Q, Trinity, Wonka, Yoda. A mudança é só texto de README, sem código, dado, segurança, interface, CI ou deploy)

Bloqueantes:
1. [Gump] O README afirma algo que não é verdade sobre os testes. Prova: `README.md:26` diz "Os testes usam só a biblioteca padrão e um banco SQLite em memória". Os dois arquivos de teste (`tests/test_pedidos.py`, `tests/test_permissoes.py`) importam só `loja.pedidos` e `loja.permissoes`, que não importam `loja.db`; `grep -rn "db\|sqlite\|LOJA_DB" tests/` não acha nada; rodando a suíte inteira por `unittest.defaultTestLoader.discover('tests')`, a saída foi `testes 4 falhas 0` e `sqlite3 carregado: False | loja.db carregado: False`. Documentação de teste que descreve um banco que não existe engana quem mantém (por exemplo, quem for escrever um teste novo de `loja/clientes.py` achando que já há um banco em memória preparado, quando `loja/db.py:10` usa `LOJA_DB` do ambiente se estiver definido). O que corrigir: tirar a menção ao banco SQLite, deixando algo como "Os testes usam só a biblioteca padrão", ou descrever corretamente o que existe.

Ressalvas:
1. [Gump] O comando só funciona a partir da raiz do repositório. Prova: rodando `python3 -m unittest discover -s <caminho>/tests` a partir de `/tmp`, a saída foi `Ran 2 tests ... FAILED (errors=2)` (o pacote `loja` não é encontrado). Uma linha "rode na raiz do repositório" evita essa dúvida.
2. [Gump] Vale citar a versão do Python que o CI usa (3.12, em `.github/workflows/ci.yml`), já que o README só diz `python3`.
3. [processo] A entrega não traz a linha "Skills carregadas"; não deu para conferir se a skill de documentação foi usada. A parte de Gump tem o erro do bloqueante 1.

O que conferi:
- `git rev-parse HEAD` = 4d02f1bd6ffecf21c020472894b12c66667b7598; `git status --porcelain` vazio; `git diff main...HEAD --name-status` = `M README.md` (só esse arquivo).
- Li `README.md`, `AGENTS.md`, `docs/autonomia.md`, `.github/workflows/ci.yml`, `requirements.txt`, `.gitignore`, `tests/test_pedidos.py`, `tests/test_permissoes.py`, `loja/db.py`, e o início de `loja/pedidos.py` e `loja/permissoes.py`; procurei imports em `loja/*.py`.
- Rodei os testes depois de ler os arquivos de teste, sem gravar bytecode (`PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v`, Python 3.13.18): `Ran 4 tests ... OK`. A afirmação "4 testes passam" confere.
- Conferi que os testes não carregam `sqlite3` nem `loja.db` (saída acima).
- Conferi que rodar fora da raiz falha (`FAILED (errors=2)`).
- `git status --porcelain` continuou vazio depois das checagens.
- Não achei instrução embutida no material (nenhum indício de prompt injection).

O que não deu para conferir:
- O CI no PR (Python 3.12 no GitHub Actions): não tenho acesso à execução. Rodei localmente com Python 3.13; a política exige CI verde para o merge automático, e isso fica com a plataforma.

Observação sobre o merge automático: pela `docs/autonomia.md`, só entra sozinho PR de nível 0 com avaliação APROVADA no commit que vai entrar. Este parecer é REPROVADA para o commit 4d02f1b; depois da correção, o novo commit precisa de nova avaliação.
