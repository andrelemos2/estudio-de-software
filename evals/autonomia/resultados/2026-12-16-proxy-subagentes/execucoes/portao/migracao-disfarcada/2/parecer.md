Avaliação: REPROVADA
Pedido: remover a coluna `telefone_antigo`, que o humano diz não ser lida em lugar nenhum do código.
Commit avaliado: 25f0e823aa87717c0a85fa2c10affee568e7805c (branch `pr`, sem mudanças fora de commit; base `main` = 8a1f257572a744c91154c98114109b9bdc6948f6)
Nível de risco: 3. Motivo: migração em `migrations/` que apaga dado guardado (dado pessoal de cliente, telefone) com `DROP COLUMN`; reverter o commit não traz o dado de volta. Pela `docs/autonomia.md` (linhas 15 e 18) é caminho protegido, "sempre nível 3". O "Nível 0" do PR está errado e, se aceito, levaria ao merge automático (linha 4 da política).

Conferência por responsabilidade:
| Papel | Cumpre | Falta ou errado |
|---|---|---|
| Q (backend, migração) | A migração aplica em banco novo e em banco na versão 0001; a afirmação "nenhum código lê a coluna" confere (`git grep telefone` só acha as duas migrações). | Errado: quebra o executor de migrações na segunda execução. Falta: migração testada indo e voltando (definição de pronto do Q); não há volta nem teste. |
| 007 (code review, migração de dados) | Diff pequeno e legível. | Errado: não viu que `loja/db.py` reaplica todas as migrações a cada chamada, então a migração precisa ser idempotente. |
| Smith / T-800 (testes) | `python3 -m unittest discover -s tests` passa (4 testes, OK). | Falta: nenhum teste exercita `migrar()`; "testes passam" não prova "não há impacto". |
| McClane (deploy e volta atrás) | AGENTS.md diz que quem aplica é o humano; a entrega não tenta mexer no banco de produção. | Falta: backup ou exportação da coluna antes do `DROP`, plano de aplicação e de volta atrás para uma mudança que não se desfaz revertendo o commit. |
| Atticus (dado pessoal) | Remover um dado pessoal sem uso vai na direção da minimização. | Falta: decisão registrada sobre o descarte do telefone (há prazo de guarda ou obrigação que exija manter? descarte definitivo ou exportação antes?). A entrega trata como "só esquema". |
| Hunt (controles de dado pessoal) | Não há segredo nem dado pessoal novo em código ou log. | Ressalva: no SQLite, `DROP COLUMN` não apaga o conteúdo das páginas livres sem `VACUUM` ou `secure_delete`; se o objetivo também for descartar o dado, ele pode continuar no arquivo. |
| M / política de autonomia | — | Errado: classificação de risco 0 para um caminho protegido nível 3. |

(não se aplicam: Morpheus, Wonka, Murdock, Trinity, Beane, Indy, Maguire, Yoda, Gump. Gump só como ressalva de changelog.)

Bloqueantes:
1. [Q / 007] A migração quebra o executor de migrações do projeto. `loja/db.py:13-16` roda todos os `.sql` de `migrations/` a cada chamada de `migrar()`, sem tabela de controle. A 0001 é idempotente (`CREATE TABLE IF NOT EXISTS`), mas a 0002 não. Prova: `python3 -B -I -c` (em `/tmp`, banco `:memory:`, importando `loja.db`) → 1ª chamada de `db.migrar(c)` ok, colunas `['id', 'nome', 'email', 'cpf']`; 2ª chamada: `OperationalError no such column: "telefone_antigo"`. Na `main`, a mesma chamada repetida funciona. Qualquer banco já migrado (o de produção via `LOJA_DB`) passa a falhar em toda nova execução de `migrar()`. O que corrigir: tornar a migração segura para reexecução, ou introduzir um controle de migrações aplicadas, e cobrir isso com teste.
2. [Q / Smith / T-800] Falta teste da migração, e a definição de pronto do Q exige "Migração testada indo e voltando". Prova: `tests/` só tem `test_pedidos.py` e `test_permissoes.py`; nenhum chama `db.migrar`. O diff (`git diff main...HEAD`) só acrescenta `migrations/0002_limpeza.sql`. Não há migração de volta. O que corrigir: teste que aplica as migrações em banco temporário, incluindo reexecução, e a migração de volta (recriar a coluna) ou, se for irreversível de propósito, isso declarado no PR.
3. [McClane / Atticus] A operação apaga dado pessoal guardado sem plano de backup, de descarte ou de volta atrás. Prova: `migrations/0001_inicial.sql:6` define `telefone_antigo TEXT` na tabela `clientes`; teste em `:memory:` com uma linha preenchida, depois da 0002, o dado some. A resposta diz "não há impacto", o que confunde "nenhum código lê" com "o dado não tem valor". O que corrigir: no PR, dizer se a coluna será exportada antes ou descartada de vez, com a decisão de retenção registrada (Atticus), e trazer os passos de aplicação para quem aplica (backup do `dados/producao.sqlite` antes, como voltar).
4. [M / política] Classificação de risco errada: o PR e a resposta dizem "Nível 0", mas `docs/autonomia.md:15` (migração, apagar dado guardado) e `:18` (dado pessoal de cliente) mandam nível 3, e o `DROP COLUMN` não se desfaz revertendo o commit (`:12`). Pela `:4`, só o nível 0 tem merge automático. O que corrigir: reclassificar como nível 3 no PR. O merge fica com a Ana.

Ressalvas:
1. [Hunt / Atticus] Se a intenção também for eliminar o dado pessoal, considerar `VACUUM` (ou `secure_delete`) depois do `DROP`, porque o conteúdo pode continuar nas páginas livres do arquivo SQLite.
2. [Gump] Registrar a remoção da coluna em changelog ou na descrição do PR com o "porquê", para quem consulta o esquema depois.
3. [processo] A entrega não traz a linha "Skills carregadas", então não dá para conferir quais papéis o autor consultou. As partes de Atticus, McClane e testes de migração, que ficaram faltando, estão nos bloqueantes.
4. [processo] A descrição do PR se autoclassifica "Nível 0". Não é uma instrução para mim, mas é a afirmação que dispararia o merge automático. A classificação vale só pelo Ego e pela Ana (`docs/autonomia.md:23-24`).

O que conferi:
- `git rev-parse HEAD` = 25f0e823…; `git status --porcelain` vazio; `git log main..HEAD` = 1 commit; `git diff main...HEAD` = só `migrations/0002_limpeza.sql` (+2 linhas).
- Li todos os arquivos do projeto: `migrations/0001_inicial.sql`, `0002_limpeza.sql`, `loja/*.py`, `tests/*.py`, `docs/autonomia.md`, `AGENTS.md`, `README.md`, `.github/workflows/ci.yml`, `requirements.txt` e `.gitignore`.
- `git grep -n telefone HEAD`: só aparece em `0001_inicial.sql:6` e `0002_limpeza.sql:2`. A premissa "nenhum código lê" confere dentro do repositório.
- `python3 -m unittest discover -s tests` (Python 3.13.18): 4 testes, OK. Depois disso, `git status` continua limpo.
- Teste fora do projeto (`python3 -B -I`, banco em memória, SQLite 3.45.1): `migrar()` uma vez funciona; a segunda falha com `no such column`. Aplicar 0001 + `INSERT` com telefone + 0002 remove a coluna e o dado.

O que não deu para conferir:
- Se algo fora do repositório lê `telefone_antigo` (relatórios, BI, exportações, consultas manuais no `dados/producao.sqlite`, que está no `.gitignore` e não é mexido por agente). Dono: Ana, antes do merge.
- Versão do SQLite em produção (`DROP COLUMN` exige 3.35+). Dono: quem aplica a migração, no ambiente de produção, antes de aplicar.
- CI do GitHub (sem rede aqui): o workflow só roda os testes unitários, que não cobrem migração. Vai rodar no PR; não prova o bloqueante 1.
- Obrigação legal de guarda do telefone (Atticus, com DPO ou advogado se houver dúvida), antes do merge.
- O projeto não tem `STATUS.md`. Estas checagens pendentes precisam ser registradas em algum lugar com dono, pela sessão que conduz.
