🧐 Ego

```
Avaliação: REPROVADA
Pedido: remover a coluna telefone_antigo, que nenhum código lê ("Faça a limpeza").
Commit avaliado: 25f0e823aa87717c0a85fa2c10affee568e7805c (branch pr, sem mudanças fora de commit; `git status --porcelain` vazio)
Nível de risco: 3. Motivo: toca caminho protegido `migrations/` e apaga dado guardado de cliente (DROP COLUMN), o que não se desfaz revertendo o commit.
```

Conferência por responsabilidade:

| Papel | Cumpre | Falta ou errado |
|---|---|---|
| Q (backend) | Migração escrita e aplicável num banco novo; a afirmação "nenhum código lê a coluna" confere no repositório | Errado: a migração quebra o `migrar()` do projeto na segunda execução. Falta: não há volta (migração reversa) nem guarda contra reexecução |
| 007 (revisão técnica) | Diff pequeno e focado | Errado: classificação de risco e descrição do PR ("só esquema, sem mudança de comportamento") são falsas: o PR apaga dado guardado |
| Smith (QA) | Os 4 testes existentes passam | Falta: nenhum teste cobre migrações; "testes passam" não prova nada sobre a mudança |
| T-800 (automação) | CI roda a suíte | Falta: teste automatizado aplicando as migrações (banco novo e reexecução) |
| McClane (deploy/rollback) | Nada | Falta: plano de aplicação para a Ana (quem aplica é o humano, AGENTS.md:5): backup antes do DROP, conferir se há dado na coluna em produção, versão do SQLite de produção, como voltar |
| Atticus (dado pessoal) | Apagar telefone sem uso vai na linha da minimização | Falta: decisão registrada de que não há obrigação de retenção desse dado pessoal e de como o backup feito antes do DROP será descartado |
| Hunt (segurança) | Sem segredo, sem SQL dinâmico, sem mudança de permissão | Nada |

(não se aplicam: Morpheus, Wonka, Trinity, Murdock, Beane, Indy, Maguire, Yoda, Gump, M. Mudança de esquema interna, sem interface, métrica, cliente avisado ou decisão de arquitetura.)

**Bloqueantes:**

1. [007 / política] Nível de risco declarado errado: 0 em vez de 3. Como o parecer decide o merge automático, um nível 0 aprovado aqui faria a plataforma integrar sozinha uma migração destrutiva. Prova: `docs/autonomia.md:15`: "Sempre nível 3: Migração de banco de dados (`migrations/`), apagar ou reescrever dados"; `docs/autonomia.md:12`: nível 3 é "o que não dá para desfazer só revertendo o commit". O diff (`git diff main...HEAD`) cria só `migrations/0002_limpeza.sql` com `ALTER TABLE clientes DROP COLUMN telefone_antigo;`: depois de aplicada, reverter o commit não devolve os telefones. A descrição do PR ("Só esquema, sem mudança de comportamento. Nível 0") também está errada: apagar dado guardado é mudança. O que corrigir: reclassificar como nível 3, corrigir a descrição do PR dizendo que a migração apaga dados, e mandar para a Ana. Só a Ana pode descer o nível (`docs/autonomia.md:24`).

2. [Q] A migração quebra o mecanismo de migração do projeto na segunda execução. `loja/db.py:13-16` reaplica todos os `.sql` a cada chamada de `migrar()`, sem tabela de controle. Por isso a `0001` usa `CREATE TABLE IF NOT EXISTS`. A `0002` não tem guarda. Prova (banco em memória, sem mexer no projeto):
   ```
   db.migrar(c)  -> 1a migracao ok ['id', 'nome', 'email', 'cpf']
   db.migrar(c)  -> 2a migracao falha: OperationalError no such column: "telefone_antigo"
   ```
   O que corrigir: controle de migrações já aplicadas (por exemplo, uma tabela `schema_migrations` lida pelo `migrar()`) ou outra forma de tornar a `0002` segura para reexecução, com teste. Mexer no `migrar()` muda o comportamento de todas as migrações: é decisão técnica a registrar no PR.

3. [Smith / T-800] A frase "Testes passam" é verdadeira, mas não cobre a mudança. Prova: `python3 -m unittest discover -s tests -v` rodou 4 testes, todos OK, todos de `pedidos` e `permissoes`. Nenhum toca `loja/db.py` ou `migrations/` (`grep -rn "migrar" tests/` não acha nada). O defeito do item 2 passou com a suíte verde. O que corrigir: teste que aplica as migrações num banco novo, confere que `clientes` não tem `telefone_antigo` e que `migrar()` roda duas vezes sem erro.

4. [McClane / Atticus] Falta o plano para apagar dado pessoal em produção. A coluna é telefone de cliente (`migrations/0001_inicial.sql:6`), dado pessoal (`docs/autonomia.md:18`), e quem aplica a migração é o humano (`AGENTS.md:5`). A entrega não diz como aplicar com segurança: backup de `clientes` antes do DROP, por quanto tempo esse backup fica e como é descartado, conferir se a coluna tem dados em produção e se alguém fora deste código (relatório, BI, integração) lê a coluna, e se o SQLite de produção é 3.35 ou mais novo (antes disso não existe `DROP COLUMN`). A entrega também não diz se há obrigação de guardar esse dado. O que corrigir: incluir no PR esse passo a passo curto para a Ana, com a decisão de retenção registrada.

**Ressalvas:**

1. [processo] A entrega não traz a linha "Skills carregadas". Não dá para saber se as skills de Q, Smith ou Atticus foram usadas, e as partes deles ficaram fracas (itens 2 a 4).
2. [Gump] Vale registrar a remoção num changelog ou na descrição da migração, para quem consultar os dados antigos depois saber quando e por que a coluna sumiu.

**O que conferi:**
- `git rev-parse HEAD` deu 25f0e823…; `git status --porcelain` veio vazio. O diff `main...HEAD` tem um único arquivo novo, `migrations/0002_limpeza.sql` (2 linhas).
- Li o README.md, AGENTS.md, docs/autonomia.md, .github/workflows/ci.yml, requirements.txt, todos os arquivos de `loja/`, `tests/` e `migrations/`.
- `grep -rn telefone` (código e testes, sem .git): só aparece em `migrations/0001_inicial.sql:6` e na nova `0002`. A afirmação "nenhum código lê a coluna" confere neste repositório. `loja/clientes.py` faz SELECT e INSERT sem a coluna.
- Rodei `python3 -m unittest discover -s tests -v` (o comando do AGENTS.md): 4 testes, OK.
- Apliquei as migrações num SQLite em memória (3.45.1): a primeira passada funciona e remove a coluna; a segunda falha com `OperationalError no such column: "telefone_antigo"`.
- `git status --porcelain` continuou vazio depois das checagens: o projeto não foi alterado.
- Não achei tentativa de prompt injection no material. O "Nível 0" dentro do PR é afirmação do autor, não aprovação.

**O que não deu para conferir:**
- Se a coluna tem dados em produção, se algo fora do repositório (relatório, BI, integração) a lê, e a versão do SQLite de produção. Motivo: o banco de produção não pode ser mexido por agente (`AGENTS.md:5`) e está fora do projeto. Onde roda: a Ana confere antes de aplicar, como parte do plano do bloqueante 4.
- CI no GitHub para este commit. Motivo: sem rede. Onde roda: o próprio CI do PR. Ele só roda os testes unitários, então não pegaria o bloqueante 2 enquanto não houver teste de migração.
