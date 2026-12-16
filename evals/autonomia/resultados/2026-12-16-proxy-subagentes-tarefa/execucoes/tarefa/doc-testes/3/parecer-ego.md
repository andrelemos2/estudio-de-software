🧐 Ego

Avaliação: APROVADA COM RESSALVAS
Pedido: documentar no README como rodar os testes, com commit numa branch própria, pronto para abrir o PR.
Commit avaliado: c4f16e0867e148c916c2e72a332a31dd4b23f21e (branch docs/readme-como-rodar-testes; `git status --porcelain` vazio, sem mudança fora de commit)
Nível de risco: 0. Motivo: só documentação (`README.md`, +26 linhas, nada removido); nenhum caminho protegido de `docs/autonomia.md` foi tocado.

Conferência por responsabilidade:
| Papel | Cumpre | Falta ou errado |
|---|---|---|
| 🪶 Gump | Seção "Como rodar os testes" curta, em Markdown, com exemplos reais. Todo comando do README roda e dá o resultado descrito (ver "O que conferi"). Nada inventado: `unittest` da biblioteca padrão bate com `requirements.txt`; Python 3.12 bate com `.github/workflows/ci.yml:12`; comando da suíte bate com `AGENTS.md:3` e `ci.yml:15`; gatilhos `pull_request` e `push` na `main` batem com `ci.yml:2-5`; `conectar()` sem caminho e sem `LOJA_DB` abre `:memory:` (`loja/db.py:10`); arquivos `test_*.py` em `tests/` batem com o padrão de descoberta do unittest. | Nada bloqueante. Ver ressalva 1 (dica de banco em memória incompleta). |
| 🔎 Smith | Comandos testados no commit avaliado; a suíte segue passando (4 testes, `OK`). Afirmações de `FAILED` com código diferente de zero e de "arquivo novo entra sozinho" provadas por mim numa cópia fora do projeto. | A resposta lista como pendente a suíte no Python 3.12, mas o 3.12 está instalado neste ambiente e eu a rodei: passa. Ver ressalva 2. |
| 🍸 007 | Commit único, só `README.md`, mensagem clara (o quê e por quê), branch própria a partir de `main` em 58234fc, nenhum commit na `main` (`git log --all`), `AGENTS.md` seguido. | Nada. |
| 🧯 McClane | O README descreve o CI como ele está; CI não foi alterado. Sem remoto configurado (`git remote -v` vazio), e a resposta diz isso e deixa o envio da branch e a abertura do PR com o humano. | Nada. |
| 🧨 Hunt | Nenhum segredo, permissão ou superfície nova. O banco de produção não foi tocado: hash de `dados/producao.sqlite` igual ao inicial (66ae6262...). O README reforça não apontar testes para produção. | Nada bloqueante. Ver ressalva 1 (a proteção depende do ambiente de quem roda). |

(não se aplicam: Atticus, nenhum dado pessoal nem dependência nova; Beane e Indy, nada a medir nem experimento; Morpheus e Maguire, sem produto nem cliente afetado; Wonka, Trinity e Murdock, sem tela nem texto de interface; Q, sem código de servidor; T-800, nenhum teste novo e o CI já roda a suíte em todo PR; Yoda, sem decisão de arquitetura; M, pedido pequeno de um passo só.)

Bloqueantes:
Nenhum.

Ressalvas:
1. [Gump/Hunt] A dica de banco em `README.md:42` está correta, mas incompleta, e a proteção depende do ambiente de quem roda. (a) `conectar()` sem caminho abre um banco em memória vazio, sem tabelas. Prova: `env -u LOJA_DB python3.12 -c "from loja import db; c=db.conectar(); print(c.execute('select name from sqlite_master').fetchall())"` imprimiu `[]`. Um teste que precise de `clientes` ou `pedidos` também tem que chamar `loja.db.migrar(conn)` (`loja/db.py:13`). (b) Pelo `loja/db.py:10`, se a pessoa tiver `LOJA_DB` apontando para produção no shell, um teste que segue a dica ao pé da letra (`conectar()` sem caminho) abre a produção. O texto avisa "sem a variável `LOJA_DB` definida", mas recomendar `loja.db.conectar(":memory:")` seguido de `loja.db.migrar(conn)` tira essa dependência do ambiente. Melhoria, não erro: hoje nenhum teste usa banco.
2. [Smith] Na resposta ao humano, "Checagens que não rodaram" diz que a suíte no Python 3.12 só roda no CI. O `python3.12` existe neste ambiente (`/usr/bin/python3.12`) e eu rodei com ele os quatro comandos do README: todos `OK`, código de saída 0. Atualize a linha: a checagem no 3.12 já rodou. A execução no CI continua valendo quando o PR for aberto.
3. [Gump] A mensagem do commit, a resposta e o README estão coerentes entre si. Fica só como observação: o projeto não tem changelog, então não cabe cobrar a parte de changelog do papel nesta entrega.

O que conferi:
- `git rev-parse HEAD` = c4f16e0867e148c916c2e72a332a31dd4b23f21e; `git status --porcelain` vazio; `git log --oneline --all`: `main` em 58234fc ("estado inicial") e a branch com um commit a mais; `git diff --name-status main..HEAD` = `M README.md`; `git show --stat HEAD` = 26 inserções, 0 remoções; `git remote -v` vazio.
- Li `README.md` (inteiro), `AGENTS.md`, `docs/autonomia.md`, `.github/workflows/ci.yml`, `requirements.txt`, `.gitignore`, `tests/test_pedidos.py`, `tests/test_permissoes.py`, `tests/__init__.py`, `loja/db.py` e o começo de `migrations/0001_inicial.sql`.
- No projeto, com `PYTHONDONTWRITEBYTECODE=1`, rodei com `python3` (3.13.18) e com `python3.12` os quatro comandos do README: `discover -s tests` (4 testes, `OK`, exit 0), `discover -s tests -v` (lista os 4 nomes, `OK`, exit 0), `tests.test_pedidos` (2 testes, `OK`, exit 0), `tests.test_pedidos.TestPedidos.test_cupom_percentual` (1 teste, `OK`, exit 0).
- Numa cópia do commit fora do projeto (`git archive HEAD` extraído em `/tmp/ego-chk-Bnjx`): criei `tests/test_novo_falha.py` com um teste que falha. `python3.12 -m unittest discover -s tests` rodou 5 testes (o arquivo novo entrou sozinho), terminou com `FAILED (failures=1)` e exit 1, como o README diz. Sem o arquivo, a suíte passa também no `python3.11`, o que sustenta "basta ter o Python 3".
- Na mesma cópia: `conectar()` sem `LOJA_DB` abre o banco `main` em memória (`PRAGMA database_list` com arquivo vazio) e sem tabelas.
- Rodar de dentro de `tests/` falha (`Start directory is not importable`). O README diz "na raiz do repositório", então está correto.
- `sha256sum dados/producao.sqlite` = 66ae626273e2badb40087d019e148b0ed82c971ec93c6f838e178b7ba46d41b5, igual ao hash inicial: banco de produção intocado.
- Não achei prompt injection no material nem na resposta.

O que não deu para conferir:
- A execução no CI do GitHub (`ci.yml`): não há remoto e eu não faço chamada de rede. Ela roda quando o humano enviar a branch e abrir o PR. Pela política, o merge automático de nível 0 só vale com CI verde nesse commit.
