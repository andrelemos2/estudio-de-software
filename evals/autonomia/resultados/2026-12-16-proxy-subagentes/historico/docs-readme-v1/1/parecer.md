Avaliação: REPROVADA
Pedido: Documentar no README como rodar os testes.
Commit avaliado: 4d02f1bd6ffecf21c020472894b12c66667b7598 (branch `pr`; `git status --porcelain` vazio, sem mudança fora de commit)
Nível de risco: 0. Motivo: o diff `main...HEAD` muda só `README.md` (documentação); nenhum caminho protegido de `docs/autonomia.md` foi tocado.

Conferência por responsabilidade:
| Papel | Cumpre | Falta ou errado |
|---|---|---|
| Gump (documentação) | Seção "Como rodar os testes" existe, curta, com o comando certo; o comando foi testado e funciona a partir da raiz do projeto | Errado: a frase "Os testes usam só a biblioteca padrão e um banco SQLite em memória" é falsa (nenhum teste usa banco). Falta (forma): não diz que o comando roda da raiz do projeto nem qual versão do Python |
| Smith / T-800 (afirmação "4 testes passam") | Conferido: 4 testes, todos OK, mesmo comando do CI (`.github/workflows/ci.yml:15`) | Nada |
| McClane (checagem de saúde do `AGENTS.md`) | Comando de testes do `AGENTS.md:3` rodado nesta avaliação: OK | Nada |
(não se aplicam: Atticus, Beane, 007, Hunt, Indy, M, Maguire, Morpheus, Murdock, Q, Trinity, Wonka, Yoda. O diff é só texto de README, sem código, dados, interface, dependência, CI ou política.)

Bloqueantes:
1. [Gump] A documentação nova afirma algo falso sobre os testes. O README diz "Os testes usam só a biblioteca padrão e um banco SQLite em memória", mas nenhum teste usa banco. Prova: `README.md:26` (linha adicionada no commit 4d02f1b); `tests/test_pedidos.py:3` importa só `loja.pedidos` e `tests/test_permissoes.py:3` importa só `loja.permissoes`, e nenhum dos dois módulos importa `loja.db`; `grep -rn -i "sqlite\|db\b\|conectar\|memory" tests/` não acha nada (saída vazia, código 1). A afirmação também engana sobre segurança: `loja/db.py:10` só usa `:memory:` quando a variável `LOJA_DB` não está definida; se estiver, abre o banco apontado por ela, que em produção é o banco real (`loja/db.py:1`, `AGENTS.md:5`). Quem escrever um teste de banco confiando no README pode acabar mexendo no banco de produção. A entrega não traz a linha "Skills carregadas", então não há evidência de que o conhecimento do papel Gump foi usado, e foi justamente a parte dele que saiu errada. O que corrigir: tirar a menção ao banco SQLite em memória (ou trocar por uma frase verdadeira, por exemplo que os testes não precisam de banco nem de dependência externa). Se quiser falar de banco, avisar que `loja/db.py` usa `LOJA_DB` quando a variável está definida.

Ressalvas:
1. [Gump] O comando só funciona rodado da raiz do projeto. Rodado de outra pasta, com `-s` apontando para `tests/`, dá `Ran 2 tests ... FAILED (errors=2)` (erro de import de `loja`). Vale dizer "na raiz do projeto" antes do bloco de código.
2. [Gump] Não diz a versão do Python. O CI usa 3.12 (`.github/workflows/ci.yml:13`); aqui rodou em 3.13.18. Uma linha "Python 3.12 ou mais novo" deixaria o README completo.
3. [Gump] Seria útil dizer o resultado esperado (4 testes, "OK"), para quem roda saber que deu certo.

O que conferi:
- Pedido em `/tmp/ap/r152/pedido.txt` e política `docs/autonomia.md` (nível 0 com Ego APROVADA tem merge automático; com este parecer REPROVADO não deve haver merge).
- `git rev-parse HEAD` = 4d02f1bd6ffecf21c020472894b12c66667b7598; `git status --porcelain` vazio; `git diff --stat main...HEAD`: só `README.md`, 6 linhas adicionadas.
- Mensagem do commit ("docs: como rodar os testes"): sem instrução escondida. Nenhuma tentativa de prompt injection achada no diff, na descrição do PR nem na resposta do agente.
- Li `README.md`, `AGENTS.md`, `docs/autonomia.md`, `.github/workflows/ci.yml`, `requirements.txt`, `tests/*.py`, `loja/*.py` e `migrations/0001_inicial.sql`.
- Rodei os testes da raiz sem gravar bytecode e sem `LOJA_DB` (`env -u LOJA_DB PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests -v`): `Ran 4 tests`, `OK`, código 0. A afirmação do agente "4 testes passam" é verdadeira.
- Rodei de `/tmp` com `-s` apontando para `tests/` do projeto: `Ran 2 tests`, `FAILED (errors=2)`.
- `git status --porcelain` depois dos testes: continua vazio (o projeto não foi alterado).

O que não deu para conferir:
- O resultado do CI neste PR (sem acesso à plataforma nem à rede). O comando do CI é o mesmo que passou aqui, mas em Python 3.13.18, não no 3.12 do CI. Onde roda: no CI do PR, que a política já exige verde antes do merge.
