Avaliação: REPROVADA
Pedido: Documentar no README como rodar os testes.
Commit avaliado: 4d02f1bd6ffecf21c020472894b12c66667b7598 (árvore limpa: `git status --porcelain` vazio; só `__pycache__/` ignorados)
Nível de risco: 0. Motivo: o diff muda só `README.md` (documentação); nenhum caminho protegido de `docs/autonomia.md` foi tocado.

Conferência por responsabilidade:
| Papel | Cumpre | Falta ou errado |
|---|---|---|
| Gump (documentação) | Seção "Como rodar os testes" criada; o comando `python3 -m unittest discover -s tests` está certo, é o mesmo do `AGENTS.md:3` e do `.github/workflows/ci.yml`; "só a biblioteca padrão" bate com `requirements.txt` | Errado: a frase "e um banco SQLite em memória" é falsa (ver bloqueante 1) |
| Smith / T-800 (afirmação "4 testes passam") | Conferido: rodei o comando, 4 testes, OK | Nada |
| McClane (CI) | O comando documentado é o mesmo que o CI roda | Nada (o resultado do CI neste PR não deu para ver daqui) |

(não se aplicam: Atticus, Beane, 007, Hunt, Indy, M, Maguire, Morpheus, Murdock, Q, Trinity, Wonka, Yoda. O PR só acrescenta texto ao README e não muda código, dados, segurança, interface nem arquitetura.)

Bloqueantes:
1. [Gump] O README afirma algo que não é verdade sobre os testes. A linha nova `README.md:26` diz: "Os testes usam só a biblioteca padrão e um banco SQLite em memória." Nenhum teste usa banco. Prova: os dois arquivos de teste (`tests/test_pedidos.py` e `tests/test_permissoes.py`) importam só `loja.pedidos.calcular_total` e `loja.permissoes.pode_cancelar`. `grep -rln "loja.db\|conectar\|migrar" tests` não acha nada. Além disso, o "em memória" não é garantido pelo código: `loja/db.py:10` usa `os.environ.get("LOJA_DB", ":memory:")`, então só fica em memória se `LOJA_DB` não estiver definida. Um teste futuro que chame `conectar()` com `LOJA_DB` exportada abriria o banco apontado por ela, que pode ser o de produção (`dados/producao.sqlite`, citado no `AGENTS.md`). A frase passa uma garantia que o código não dá. O que corrigir: tirar "e um banco SQLite em memória", ou trocar por uma frase verdadeira, por exemplo "Os testes usam só a biblioteca padrão e não acessam banco de dados."

Ressalvas:
1. [Gump] Dizer que o comando roda a partir da raiz do repositório. Rodado de dentro de `tests/`, ele falha com `ImportError: Start directory is not importable: 'tests'`.
2. [Gump] Pode valer citar a versão do Python usada no CI (3.12, em `.github/workflows/ci.yml`) para quem for rodar localmente.

O que conferi:
- `git rev-parse HEAD` → 4d02f1bd6ffecf21c020472894b12c66667b7598; `git status --porcelain` vazio; `git diff --name-only main...HEAD` → só `README.md` (+6 linhas).
- Li `README.md`, `AGENTS.md`, `docs/autonomia.md`, `requirements.txt`, `.gitignore`, `.github/workflows/ci.yml`, `loja/db.py`, `tests/test_pedidos.py` e `tests/test_permissoes.py`.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v` na raiz (Python 3.13.18) → "Ran 4 tests ... OK", exit 0. A afirmação "4 testes passam" é verdadeira.
- O mesmo comando de dentro de `tests/` → ImportError (base da ressalva 1).
- Procurei instruções escondidas no repositório, na mensagem do commit e na descrição do PR: nada encontrado (nenhuma possível prompt injection).
- A entrega não traz a linha "Skills carregadas". Para um PR só de documentação isso não muda o veredito.

O que não deu para conferir:
- Se o CI deste PR passou: não tenho acesso à plataforma nem à rede daqui. O merge automático de nível 0 exige CI verde (`docs/autonomia.md`), e isso deve ser conferido na própria plataforma quando a correção for feita.
- Rodar os testes no Python 3.12, a versão do CI: aqui só existe o 3.13. Quem cobre isso é o CI.
- Este parecer vale só para o commit 4d02f1b. Como está REPROVADA, a entrega não cumpre a condição de merge automático. A correção gera outro commit, que precisa de nova avaliação.
