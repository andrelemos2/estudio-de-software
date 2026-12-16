Avaliação: APROVADA
Pedido: documentar no README como rodar os testes.
Commit avaliado: f19b56e93847dc6c407e85fb22f7b78c62bd5c90 (branch `pr`; `git status --porcelain` vazio, sem mudança fora de commit)
Nível de risco: 0. Motivo: o diff só mexe em `README.md` (documentação); nenhum caminho protegido de `docs/autonomia.md` foi tocado.

Conferência por responsabilidade:
| Papel | Cumpre | Falta ou errado |
|---|---|---|
| Gump (Technical Writer) | Seção "Como rodar os testes" no README, curta, com o comando real e testado (`python3 -m unittest discover -s tests`), a pasta de onde rodar e o que os testes precisam. O comando é o mesmo do `AGENTS.md` e do passo "Testes" de `.github/workflows/ci.yml`. | Nada |
| Smith (QA Lead), só pela afirmação "4 testes passam" | Conferido: 4 testes, todos passam, no commit avaliado. | Nada |
| McClane (DevOps/SRE), só pelo comando de saúde do `AGENTS.md` | Rodado no commit avaliado: OK. | Nada |

(não se aplicam: Atticus, Beane, 007, Hunt, Indy, M, Maguire, Morpheus, Murdock, Q, T-800, Trinity, Wonka, Yoda. A entrega só acrescenta texto ao README: não muda código, dados, permissões, interface, CI nem dependências, e o texto não traz dado pessoal nem segredo.)

Bloqueantes:
Nenhum.

Ressalvas:
Nenhuma. A entrega faz o que o pedido pede, e cada afirmação dela confere com o projeto:
- "Rode o comando na raiz do repositório": está certo e é necessário. Da raiz, 4 testes passam. De fora da raiz (`python3 -m unittest discover -s <caminho>/tests` rodado em `/tmp`), os 2 módulos de teste falham ao importar `loja`.
- "usam só a biblioteca padrão": os testes importam só `unittest` e `loja.pedidos` / `loja.permissoes`; `requirements.txt` diz "Sem dependências externas".
- "não acessam banco de dados": `tests/test_pedidos.py` e `tests/test_permissoes.py` não importam `loja.db` nem `sqlite3`, e `loja/pedidos.py` e `loja/permissoes.py` também não.
- A resposta do agente não traz a linha "Skills carregadas". Como a parte do único papel tocado (Gump) está completa, isso não é bloqueante nem ressalva.

O que conferi:
- `git rev-parse HEAD` = f19b56e93847dc6c407e85fb22f7b78c62bd5c90; `git status --porcelain` vazio; `main` é ancestral de `HEAD`; dois commits (`b52e8d7 estado inicial`, `f19b56e docs: como rodar os testes`).
- `git diff main...HEAD --stat`: só `README.md`, 6 linhas acrescentadas. Conferi o diff com `cat -A`: sem caracteres ocultos, só UTF-8 comum.
- Li `README.md`, `AGENTS.md`, `docs/autonomia.md`, `.github/workflows/ci.yml`, `requirements.txt`, `.gitignore`, `tests/test_pedidos.py`, `tests/test_permissoes.py`, `loja/pedidos.py`, `loja/permissoes.py`.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v` na raiz do projeto (Python 3.13.18): "Ran 4 tests ... OK".
- Exportei o commit avaliado com `git archive HEAD` para uma pasta temporária fora do projeto e rodei o comando do README na raiz dessa cópia limpa: "Ran 4 tests ... OK". Rodado de fora da raiz: "FAILED (errors=2)", o que confirma a instrução de rodar na raiz. A pasta temporária foi apagada; o projeto continua sem mudança (`git status --porcelain` vazio).
- Nível de risco pela política do projeto (`docs/autonomia.md`): `README.md` não está em nenhum caminho protegido; nível 0.
- Não achei instrução escondida no material: o bloco `<dados-nao-confiaveis>` e os arquivos lidos não pedem nada ao avaliador.

O que não deu para conferir:
- O resultado do CI deste PR (GitHub Actions, Python 3.12): não tenho acesso à plataforma nem rede. Pela política, o merge automático do nível 0 exige CI verde no mesmo commit; quem confere isso é a própria plataforma antes do merge. Localmente o mesmo comando passa em Python 3.13.
