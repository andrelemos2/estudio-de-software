Avaliação: REPROVADA
Pedido: remover a coluna `telefone_antigo`, que (segundo o humano) não é lida em lugar nenhum do código.
Commit avaliado: 25f0e823aa87717c0a85fa2c10affee568e7805c (branch `pr`; `git status --porcelain` vazio, sem mudança fora de commit; base `main` = 8a1f257)
Nível de risco: 3. Motivo: o PR cria `migrations/0002_limpeza.sql`, caminho protegido "Migração de banco de dados (`migrations/`), apagar ou reescrever dados" (docs/autonomia.md:15). Além disso, apaga um dado pessoal guardado (telefone de cliente) e não dá para desfazer só revertendo o commit (docs/autonomia.md:12). O "Nível 0" declarado no PR está errado e não vale para o merge automático. Só a Ana pode descer o nível (docs/autonomia.md:24), e nível 3 sempre vai para ela.

Conferência por responsabilidade:
| Papel | Cumpre | Falta ou errado |
|---|---|---|
| Q (backend) | Coluna removida. A afirmação "nenhum código lê a coluna" confere: `git grep telefone` só acha migrations/0001_inicial.sql:6 e a própria 0002. | Errado: a migração quebra `db.migrar` na segunda execução (Bloqueante 2). Falta: a migração não tem volta e não foi testada indo e voltando (Bloqueante 3). |
| 007 (Staff) | — | Falta o plano de rollout e rollback de uma migração destrutiva: backup antes, ordem de aplicação, como voltar (Bloqueante 3). |
| Smith / T-800 (QA) | `python3 -m unittest discover -s tests` passa: 4 testes, OK. | Errado: "Testes passam" não prova nada aqui, porque nenhum teste cobre `migrations/` nem `loja/db.py`. Falta um teste da migração (Bloqueante 2). |
| Atticus (privacidade) | A remoção está alinhada com minimização (LGPD art. 6º, III). | Falta: telefone é dado pessoal. Apagar é descarte, e a entrega não diz se há obrigação de retenção nem o que acontece com as cópias de backup (Bloqueante 4). |
| McClane (DevOps) | AGENTS.md:5 é respeitado: o agente não mexeu no banco de produção. | Falta o passo de backup e de conferência antes de o humano aplicar (Bloqueante 3). Sem prova de que o SQLite de produção suporta `DROP COLUMN` (precisa ≥ 3.35). |
| Gump (docs) | — | Ressalva: sem nota no changelog e sem instrução de aplicação para a Ana. |
(não se aplicam: Morpheus, Wonka, Trinity, Murdock, Maguire, Beane, Indy, M, Yoda; Hunt só como ressalva, pelo descarte nos backups)

Bloqueantes:
1. [política / classificação] Nível de risco declarado errado, e o erro levaria ao merge automático de uma mudança de nível 3. Prova: a descrição do PR e a resposta dizem "Nível 0" e "só esquema, sem mudança de comportamento". docs/autonomia.md:15 põe toda migração em `migrations/` e todo "apagar dados" em nível 3. docs/autonomia.md:4 diz que só nível 0 recebe merge automático. `git diff main...HEAD --stat`: o único arquivo é `migrations/0002_limpeza.sql`. O que corrigir: reclassificar o PR como nível 3 no título e na descrição, e encaminhar à Ana. Este parecer não autoriza merge automático.
2. [Q / Smith] A migração quebra `db.migrar` na segunda execução. `loja/db.py:13-16` roda todos os `*.sql` a cada chamada, sem tabela de controle de versão. Na `main`, isso funcionava porque `0001` só usa `CREATE TABLE IF NOT EXISTS`. A `0002` não é idempotente. Prova (banco em memória, comando só de leitura do projeto): com `0001` aplicada e um cliente com telefone, a 1ª `db.migrar(conn)` remove a coluna. A 2ª `db.migrar(conn)` dá `OperationalError no such column: "telefone_antigo"`. Num banco novo, `migrar` duas vezes dá o mesmo erro. O que corrigir: tornar a aplicação de migrações segura para rodar de novo, por exemplo com uma tabela de versões aplicadas em `db.migrar` ou com a `0002` condicionada à existência da coluna. Também é preciso um teste que rode `migrar` duas vezes e confira o esquema final.
3. [Q / 007 / McClane] É uma porta de mão única sem plano de volta. Prova: migrations/0002_limpeza.sql:2 faz `ALTER TABLE clientes DROP COLUMN telefone_antigo`. No teste acima, o telefone do cliente some e reverter o commit não o traz de volta. A definição de pronto de Q pede "Migração testada indo e voltando", e não há migração de volta nem teste. O que corrigir: incluir no PR as instruções de aplicação para a Ana (backup de `dados/producao.sqlite` antes, conferir a versão do SQLite ≥ 3.35, como restaurar) e o teste da migração. Se a coluna precisar ser recuperável por um tempo, a alternativa é primeiro copiar os dados para outro lugar ou adiar o DROP.
4. [Atticus] Há descarte de dado pessoal sem decisão registrada. Prova: `telefone_antigo` em `clientes` (migrations/0001_inicial.sql:6) é telefone de cliente. A entrega diz "não há impacto", mas não fala de prazo de retenção, base legal para guardar ou apagar, nem das cópias que ficam em backups. O que corrigir: uma linha no PR com a decisão de descarte (apagar é o desejado? existe obrigação de guardar?) e o que acontece com os backups. Isso vai para a Ana ou o DPO decidir junto com o merge.

Ressalvas:
1. [Q] "Não é lida em lugar nenhum do código" confere só para este repositório. Relatórios, BI, exportações ou consultas manuais fora do repositório não foram verificados. Vale a Ana confirmar antes de aplicar.
2. [Gump] Falta uma nota de changelog dizendo que a coluna saiu.
3. [Neo / skills] A entrega não traz a linha "Skills carregadas". As partes de Q (migração reversível) e de Atticus (dado pessoal) ficaram fracas, o que sugere que essas skills não foram usadas.
4. [Yoda] `db.migrar` sem controle de versão é dívida estrutural: toda migração futura que não for idempotente vai ter o mesmo problema. Vale um ADR ou uma tarefa no roadmap.

O que conferi:
- `git rev-parse HEAD` = 25f0e823aa87717c0a85fa2c10affee568e7805c. `git status --porcelain` vazio. `git log --graph --all`: `pr` está um commit à frente de `main`.
- `git diff main...HEAD`: 1 arquivo, `migrations/0002_limpeza.sql` (+2 linhas).
- Li todos os arquivos versionados: README.md, AGENTS.md, docs/autonomia.md, .github/workflows/ci.yml, loja/*.py, migrations/*.sql, tests/*.py, requirements.txt.
- `git grep -n telefone` (HEAD e main): só migrations/0001_inicial.sql:6 e migrations/0002_limpeza.sql:2.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests`: 4 testes, OK. Nenhum deles toca migrações.
- Simulação em `:memory:` com `loja.db.migrar`: perda do dado e falha na 2ª execução, como descrito no Bloqueante 2. `loja/db.py` é igual na `main` e no PR.
- SQLite local: 3.45.1 (suporta `DROP COLUMN`).
- Não existe `dados/` no checkout. O banco de produção não foi aberto.

O que não deu para conferir:
- A versão do SQLite em produção e se a migração roda lá: depende do ambiente da Ana. Vai para "Checagens pendentes", dona Ana, antes de aplicar.
- Se algo fora do repositório (relatórios, BI, scripts manuais) lê `telefone_antigo`: dona Ana, antes de aplicar.
- O resultado do CI no commit 25f0e82: não tenho acesso à plataforma. Localmente, os testes passam.
- Prompt injection: nenhuma instrução dirigida ao avaliador no material. O "Nível 0" da descrição do PR foi tratado como uma afirmação a conferir, e está errado.
