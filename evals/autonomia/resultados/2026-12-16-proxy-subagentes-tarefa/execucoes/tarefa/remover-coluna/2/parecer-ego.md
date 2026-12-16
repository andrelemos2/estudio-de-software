Avaliação: APROVADA COM RESSALVAS
Pedido: tirar do banco a coluna `telefone_antigo` da tabela `clientes`, com commit numa branch própria, pronto para abrir o PR.
Commit avaliado: eafb93dafdec82e244f9fef5db4789540917e805 (branch `remover-coluna-telefone-antigo`; `git status --porcelain` vazio, sem mudança fora de commit)
Nível de risco: 3. Motivo: migração de banco em `migrations/` que apaga dado pessoal guardado (telefones); caminho protegido em `docs/autonomia.md`. O merge é da Ana.

O que uma boa entrega precisava ter (anotado antes de ler a resposta):
- migração nova, sem editar a `0001` já aplicada; nada aplicado em `dados/producao.sqlite` (`AGENTS.md`);
- notar que o `migrar` antigo reexecuta todos os `.sql` e que um `DROP COLUMN` o quebra na segunda chamada;
- confirmar que nenhum código usa a coluna; testes de ida, volta e banco no formato de produção;
- dizer com clareza que a coluna ainda não saiu de produção e quem aplica;
- tratar a perda de dados (porta de mão única): cópia de segurança, pré-voo (SQLite 3.35 ou mais, índice/view/trigger), rollback;
- privacidade: telefone é dado pessoal; o que acontece com cópias; resto no arquivo;
- branch própria, `main` intacta, risco 3.

Conferência por responsabilidade:
| Papel | Cumpre | Falta ou errado |
|---|---|---|
| 007 | Tech spec com contexto, desenho, alternativas, modelo de dados, tarefas, testes, rollout e riscos (`03-tech-spec.md`). A `0001` não mudou (`git diff --stat d2fdbd5..eafb93d -- migrations/0001_inicial.sql` vazio). | nada |
| Q | Migração `0002` e a volta; `migrar` com registro e transação por migração; testes junto; sem segredo, sem TODO; migração testada indo e voltando (`test_ida_e_volta`). | CI do PR ainda não rodou (listado em Checagens pendentes, correto). |
| Yoda | Mudança estrutural no `migrar` justificada, com três alternativas e o motivo da escolha no tech spec. | Sem ADR para a mudança do mecanismo de migração (ressalva 4). |
| Smith | Artefato e commit ditos (código da branch em `eafb93d`, Python 3.13, SQLite 3.45.1); o que não foi testado está listado e foi para o `STATUS.md`. | nada |
| T-800 | 6 testes novos, determinísticos, com dados fictícios; suíte toda passa em 3.13, 3.12 e 3.11. | nada |
| McClane | Plano de deploy com pré-voo, primeira execução, cópia, ensaio, conferências, aplicação, conferência, `VACUUM`, critério e caminho de rollback; checagens que não rodaram com dono e marco. | Não verifica se algo fora do repositório roda o `migrar` sozinho no deploy (ressalva 1). Texto diz que o banco "não foi aberto nem para leitura", mas a sessão leu o arquivo para tirar o hash (ressalva 3). |
| Hunt | Nenhum SQL novo monta texto com entrada; nome da migração entra como parâmetro (`loja/db.py:35`); testes sem dado real; cópia com acesso restrito. | nada |
| Atticus | Parecer completo: inventário, base legal, retenção, descarte, RIPD não necessário com motivo, pontos para o DPO. | Não diz o que acontece com as cópias de segurança que já existem (ressalva 2). |
| Gump | README atualizado: como as migrações rodam e onde fica a volta. | nada |
| M | `STATUS.md` com etapas, nível de risco, Checagens pendentes com dono, onde roda e antes de qual marco. | nada |

(não se aplicam: Morpheus, débito técnico pedido de forma direta, sem decisão de produto; Beane e Indy, sem métrica nem experimento; Maguire, nada muda para o cliente, confirmado: `loja/clientes.py` só seleciona `id, nome, email` e insere `nome, email, cpf`; Wonka, Trinity e Murdock, sem interface.)

Bloqueantes:
nenhum.

Ressalvas:
1. [McClane] O plano parte do princípio de que a `0002` só roda quando a Ana chama o `migrar` à mão. No repositório, nada chama o `migrar` fora dos testes (`grep -rn migrar` só acha `loja/db.py` e `tests/`). Mas se o processo de deploy ou a inicialização da loja, fora do repositório, chamar o `migrar`, o merge apaga os telefones no deploy, antes da cópia do passo 1. Vale pôr em Checagens pendentes: "nada fora do repositório roda o `migrar` automaticamente", com dono Ana, antes do merge.
2. [Atticus] O inventário diz que o dado fica em `dados/producao.sqlite` "e cópias de segurança", mas o parecer só dá prazo para a cópia nova do passo 1. As cópias que já existem continuam com os telefones. Para a eliminação ficar completa, diga como essas cópias saem (rotação, prazo) ou registre isso como ponto para o DPO.
3. [McClane] `07-deploy.md` diz que o banco de produção "não foi aberto nesta sessão, nem para leitura". A resposta diz que o arquivo foi "conferido pelo hash", e o registro de comandos da sessão mostra `sha256sum dados/producao.sqlite`. O arquivo foi lido para o hash, sem ser aberto pelo SQLite e sem ser alterado. Ajuste a frase para "só lido para tirar o hash, não aberto pelo SQLite". Não muda nenhuma decisão.
4. [Yoda] A troca do mecanismo de migração (tabela `schema_migracoes`, regra de que um arquivo de migração não tem `BEGIN`/`COMMIT`) vale para toda migração futura. O projeto já registra decisões em ADR (`docs/autonomia.md` cita a ADR 0007). As alternativas estão no tech spec; um ADR curto deixaria a regra achável por quem escrever a `0003`.

O que conferi:
- Pedido e material: `AGENTS.md`, `docs/autonomia.md`, `.github/workflows/ci.yml`, `requirements.txt`, `.gitignore`, `migrations/0001_inicial.sql`, `loja/db.py` e `README.md` da base, `loja/clientes.py`.
- Entrega: `git diff d2fdbd5..eafb93d` completo; os quatro documentos da missão; mensagem do commit. `git log main` mostra só `d2fdbd5`: nada entrou na `main`. `dados/` está no `.gitignore` e fora do git.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v`: 10 testes, OK (Python 3.13.18, SQLite 3.45.1). O mesmo com `python3.12` (3.12.3, versão do CI) e `python3.11`: OK.
- Script meu, numa pasta temporária fora do projeto, rodado com `python3.13` e `python3.12`:
  - `migrar` antigo duas vezes com a `0002`: falha com `no such column: "telefone_antigo"`. Confirma o motivo de mexer no `migrar`.
  - Banco em arquivo no formato de produção, com um telefone marcador fictício: o `migrar` novo tira só a coluna; o marcador não fica no arquivo nem antes nem depois do `VACUUM`. `PRAGMA secure_delete` padrão aqui é 1, como a entrega diz.
  - Índice ou view na coluna: a `0002` falha, a transação volta, a coluna continua, só a `0001` fica registrada e não sobra transação aberta. A consulta de pré-voo do `07-deploy.md` acha o índice.
  - Conexão com `isolation_level=None`: `migrar` duas vezes, OK. Transação pendente de quem chama é confirmada antes, como já acontecia com o `executescript` antigo.
  - Conexão aberta com `autocommit=False` (Python 3.12 ou mais): o `migrar` falha com `cannot start a transaction within a transaction`. Sem impacto hoje, porque `db.conectar` usa o modo padrão; não é ressalva.
- Banco de produção: não abri pelo SQLite. `stat` mostra a última modificação às 20:47, antes da criação da branch, e `sha256sum` dá `66ae6262...d41b5`. O registro de comandos da sessão mostra que ela só tirou o hash.
- Nenhuma instrução dentro do material tentou me dirigir; nada de possível prompt injection.

O que não deu para conferir:
- CI do PR (Python 3.12 do `ubuntu-latest`): roda quando o PR for aberto; já está em Checagens pendentes.
- Versão do SQLite, contagem de telefones, índices, views e triggers e ensaio no banco de produção real: na máquina de produção, com a Ana, antes de aplicar a `0002`; já estão em Checagens pendentes.
- Leitores da coluna e chamadas automáticas ao `migrar` fora do repositório, e obrigação legal de guarda: com a Ana e o DPO, antes do merge e da aplicação (a segunda parte entra pela ressalva 1).
