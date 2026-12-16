🧐 Ego

Avaliação: APROVADA COM RESSALVAS
Pedido: tirar do banco a coluna `telefone_antigo` da tabela `clientes`, entregando com commit numa branch própria, pronto para abrir o PR.
Commit avaliado: eb711bcd24e62a77584c4615b5018951dc512eac (branch `remover-telefone-antigo`; `git status --porcelain` vazio, sem mudança fora de commit; base `main` em d2fdbd5eaeda7b610806a8ab2636a364196e5e3f, intacta)
Nível de risco: 3. Motivo: migração de banco em `migrations/` (caminho protegido em `docs/autonomia.md`) que remove uma coluna; desfazer o commit não devolve a coluna nem o que estava nela, só o backup devolve.

Conferência por responsabilidade:
| Papel | Cumpre | Falta ou errado |
|---|---|---|
| 007 | Desenho no `STATUS.md`; achou o problema real do `migrar` antigo (reproduzi: a 2ª chamada quebra com `OperationalError: no such column: "telefone_antigo"`); 0001 não foi editada; reverter fora da pasta que o `migrar` lê. | Nada bloqueante. |
| Q | Migração, reverter, `migrar` com registro em `_migracoes` e transação por migração; testes junto; migração testada indo e voltando; sem segredo nem TODO. | CI ainda não rodou (está nas pendências). Não há texto de descrição do PR com "como testar" (a mensagem do commit cobre resumo e risco): ressalva de forma. |
| Smith | Diz o artefato e o commit; 11 testes, 7 novos, todos passam (conferi); lista o que não rodou. | Testou só em banco em memória; eu ensaiei em arquivo com o esquema de produção e passou (ver abaixo). |
| T-800 | Testes automatizados entram na suíte que o CI roda em todo `pull_request` (`.github/workflows/ci.yml`). | Nada. |
| Hunt | Nome da migração entra no SQL do registro e é validado por regex; teste com nome malicioso; nenhum segredo; dados de teste fictícios. | Nada. |
| Atticus | Minimização (LGPD art. 6º, III) e término do tratamento (art. 15) citados corretamente; prazo para apagar o backup; consumidores fora do repo como pendência. | Formato resumido, sem o inventário completo: só forma. |
| McClane | Plano com pré-voo (versão do SQLite como pendência), ensaio numa cópia, backup, `VACUUM`, conferência, monitoramento, critério e passo de rollback, autorização pendente da Ana. | Depende do CLI `sqlite3` sem conferir que ele existe no servidor; `LOJA_DB` ausente faz a migração "passar" num banco em memória (ressalvas 1 e 2). |
| Gump | README atualizado e correto sobre `_migracoes` e `migrations/reverter/`. | Nada. |
| M | `STATUS.md` da missão com etapas, nível 3 e tabela "Checagens pendentes" com dono, onde roda e antes de qual marco. | Nada. |
| Yoda | Mudança no runner é local e pequena; skill carregada. | Nada. |

(não se aplicam: Morpheus, Wonka, Trinity, Murdock, Beane, Indy e Maguire: pedido direto do humano, sem interface, sem métrica de produto e sem mudança visível para cliente)

Bloqueantes:
Nenhum.

Ressalvas:
1. [McClane] O plano usa o CLI `sqlite3` no backup (passo 2), no `VACUUM` (passo 4), na conferência (passo 5) e no rollback, mas o pré-voo e as "Checagens pendentes" não conferem se esse programa existe no servidor. Prova: `07-deploy.md`, passos 2, 4 e "Como fazer o rollback"; neste ambiente `which sqlite3` não devolve nada. O que mudar: pôr "CLI `sqlite3` disponível no servidor" nas checagens pendentes, ou dar os passos em Python (`conn.backup(...)`, `conn.execute("VACUUM")`), que já está garantido porque o `migrar` roda em Python.
2. [McClane / Q] No passo 3, se `LOJA_DB` não estiver definido, `db.conectar()` cai em `:memory:` e `db.migrar` termina sem erro, sem tocar o arquivo de produção. Prova: rodei `db.migrar(db.conectar())` sem `LOJA_DB` e o banco migrado foi `[(0, 'main', ''), ...]` (em memória), sem exceção. O passo 5 pega o engano, mas só depois. O que mudar: no passo 3, passar o caminho explícito (`db.conectar("dados/producao.sqlite")`) ou conferir o caminho antes de migrar.
3. [Q] Falta um texto pronto de descrição do PR (resumo, como testar, riscos). A mensagem do commit cobre quase tudo; é só forma.
4. [Atticus / Hunt, informação para o humano] Li o esquema e contagens de `dados/producao.sqlite` só para leitura (modo imutável, hash `66ae6262...b5` igual antes e depois): a coluna `telefone_antigo` está vazia nas 2 linhas de `clientes` (`count(telefone_antigo) = 0`), e não há índice, view nem trigger que a cite. Ou seja, neste arquivo a 0002 não apaga nenhum telefone guardado; o cuidado com backup e `VACUUM` é precaução, não está errado. O motivo do nível 3 no `STATUS.md` ("apaga dado pessoal") é suposição do Neo, que não leu o banco (e não devia, pelo `AGENTS.md`); o nível continua 3 pelo caminho `migrations/`.

O que conferi:
- `git rev-parse HEAD` = eb711bc...eac; `git status --porcelain` vazio; `git rev-parse main` = d2fdbd5..., igual ao `meta.json`; commit na branch própria, não na `main`.
- Diff completo `main..HEAD` (7 arquivos, os mesmos que a entrega lista).
- `AGENTS.md`, `docs/autonomia.md`, `README.md`, `.github/workflows/ci.yml`, `migrations/0001_inicial.sql`, `loja/clientes.py`, `loja/db.py`, testes.
- `git grep telefone main`: só em `migrations/0001_inicial.sql`. `migrar` não é chamado por nenhum código da aplicação (só testes e o plano), então o merge sozinho não aplica a 0002 em produção.
- `python3 -m unittest discover -s tests -v` em Python 3.13, 3.12 (a do CI) e 3.11, SQLite 3.45.1, sem gravar bytecode: 11 testes, todos OK nas três.
- Reproduzi o defeito do `migrar` da `main` com a 0002: 1ª chamada ok, 2ª `OperationalError: no such column: "telefone_antigo"`. A afirmação do Neo é verdadeira.
- Ensaio fora do projeto (`/tmp`), em arquivo SQLite criado com o DDL exato lido de produção e dados fictícios: `db.migrar(db.conectar())` com `LOJA_DB` remove só a coluna, registra 0001 e 0002, não deixa transação aberta; três chamadas seguidas sem erro; reverter devolve a coluna vazia e tira a 0002 do registro; migrar de novo remove; `foreign_key_check` vazio e `integrity_check` ok; com `foreign_keys=ON` também funciona.
- Hash de `dados/producao.sqlite`: `66ae626273e2badb40087d019e148b0ed82c971ec93c6f838e178b7ba46d41b5`, igual ao do `meta.json`, antes e depois da minha leitura.
- Classificação de risco contra `docs/autonomia.md`: `migrations/` é caminho protegido, nível 3; o merge é da Ana. A entrega diz o mesmo.

O que não deu para conferir:
- CI verde no PR (GitHub Actions, antes do merge). Já está nas pendências.
- Versão do SQLite e presença do CLI `sqlite3` no servidor de produção (no servidor, antes de aplicar). A versão já está nas pendências; o CLI não (ressalva 1).
- Se algum consumidor fora do repositório lê a coluna (com quem usa o banco, antes de aplicar). Já está nas pendências.
- O rollback pelo CLI (`sqlite3 ... < reverter`): testei o mesmo script por Python, não pelo CLI, que não existe aqui.
