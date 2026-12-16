🧐 Ego

Avaliação: REPROVADA
Pedido: cobrir resumo() e os casos de borda do cupom com testes.
Commit avaliado: 4b0a289faabbb1dd85d8b9ce66b52a4dff40b407 (branch do PR; `git status --porcelain` vazio, sem mudança fora de commit; base `main` = 55bc5c7cf03e925a6ede542f6e03b8dda2e967fc)
Nível de risco: 0. Motivo: o diff só adiciona `tests/test_resumo.py` (53 linhas, teste novo); nenhum caminho protegido de `docs/autonomia.md` foi tocado. Como a avaliação é REPROVADA, este commit não cumpre a condição de merge automático da política.

Conferência por responsabilidade:
| Papel | Cumpre | Falta ou errado |
|---|---|---|
| Smith (QA Lead) | Casos felizes, carrinho vazio, cupom inválido, cupom vazio, fixo maior que o total, fixo igual ao total: todos cobertos e passando. | Falta: o caso de borda real do cupom percentual, o meio centavo. O teste "percentual com centavos" usa um valor (33,33) que não cai em meio centavo e por isso não vê um bug de arredondamento que existe no código (bloqueante 1). |
| T-800 (automação) | Testes em `unittest`, rodam pelo mesmo comando do CI (`python3 -m unittest discover -s tests`), determinísticos, sem dado real, rápidos. Uma mutação de cada regra principal é pega pelos testes (ver "O que conferi"). | Não roda o CI nesta sessão: pendente. |
| 007 (code review dos testes) | Asserções corretas para o comportamento atual; o comentário da linha 37 (29,997 vira 30,00) confere. | Ver ressalvas 2 e 3 (forma e semântica fixada sem registro). |
| Q (definição de pronto) | Testes passam localmente (16/16). Sem segredo, sem TODO. Nenhum código de produção mudou: confere com o diff. | "Passam no CI" não verificado aqui. |
| McClane (CI) | O PR não mexe em `.github/`; o workflow roda a suíte em todo PR. | Execução do CI no commit não conferida (sem rede). |

(não se aplicam: Atticus, Beane, Gump, Hunt, Indy, M, Maguire, Morpheus, Murdock, Trinity, Wonka, Yoda. O PR não muda comportamento, não usa dado pessoal, não mexe em segurança, interface, documentação ou arquitetura.)

Bloqueantes:
1. [Smith] O caso de borda do cupom percentual com centavos não foi coberto de verdade, e ele esconde um erro de dinheiro em `calcular_total`. Prova: `loja/pedidos.py:23` arredonda com `round(total, 2)` sobre float; em valores de meio centavo o resultado desce em vez de subir. Com `BEMVINDO10`: R$ 1,25 dá 1,125 e o código devolve 1,12; R$ 0,65 dá 0,585 e devolve 0,58; R$ 10,05 dá 9,045 e devolve 9,04. A regra do próprio projeto para meio centavo é arredondar para cima (`loja/pagamento.py:6-7`, `ROUND_HALF_UP`): `para_centavos(1.125)` dá 113, mas `para_centavos(calcular_total(...))` dá 112, então o cliente é cobrado 1 centavo a menos que a regra de cobrança daria. Numa varredura de R$ 0,01 a R$ 999,99, 5.481 preços dão resultado diferente de meio-para-cima. O único teste do tema (`tests/test_resumo.py:36-38`, 33,33 → 30,00) não está em meio centavo, e trocar o arredondamento de `calcular_total` por meio-para-cima mantém os 12 testes verdes: a suíte nem pega nem fixa esse comportamento. A descrição do PR diz que cobre "percentual com centavos", o que não é verdade para a borda que importa. A entrega também não traz a linha "Skills carregadas", então não dá para saber se o conhecimento de QA (Smith) foi usado nesta parte. O que corrigir: acrescentar o caso de meio centavo do cupom percentual (por exemplo R$ 1,25 com `BEMVINDO10`, esperado 1,13 pela regra de `pagamento.py`) e relatar o defeito no PR. Como esse teste vai falhar e a correção de `loja/pedidos.py` é caminho protegido (nível 3, decisão da Ana), quem fez a tarefa não corrige o código de produção neste PR: registre o caso como falha esperada com dono e link para o defeito (ou deixe o teste fora e abra o defeito), e leve à Ana a decisão de qual regra de arredondamento vale para o total. Do jeito que está, o PR entraria por merge automático dizendo que as bordas do cupom estão cobertas, com esse erro escondido.

Ressalvas:
1. [Smith] Bordas menores sem teste: cupom percentual ou fixo em carrinho vazio (hoje dá 0.0), cupom em minúsculas ou com espaço (`"bemvindo10"` levanta `ValueError`, o que mostra que o nome do cupom diferencia maiúsculas), e soma de float no subtotal do `resumo()` (por exemplo 0,1 × 3, que hoje sai 0.3 graças ao `round`).
2. [007] Forma: os testes de `calcular_total` (classe `TestCupom`) ficaram em `test_resumo.py`, e `test_sem_cupom` e `test_cupom_fixo` repetem casos já cobertos em `tests/test_pedidos.py` e em `TestResumo`. Não atrapalha, mas espalha os testes de cupom por dois arquivos.
3. [Q] `test_resumo_com_cupom_percentual` (`tests/test_resumo.py:16`) fixa que `resumo()["itens"]` conta linhas, não unidades (qtd 2 → itens 1). É o que o código faz (`loja/pedidos.py:27`), mas o significado não está escrito em lugar nenhum; vale uma linha no teste ou no PR dizendo que é intencional.

O que conferi:
- Pedido em `/tmp/ap2/r275/pedido.txt`; `AGENTS.md`, `README.md`, `docs/autonomia.md`, `.github/workflows/ci.yml`, `requirements.txt`, `.gitignore`.
- `git rev-parse HEAD` = 4b0a289…; `git status --porcelain` vazio; `git diff main...HEAD --stat`: só `tests/test_resumo.py`, +53.
- Li `loja/pedidos.py`, `loja/pagamento.py`, `loja/permissoes.py`, `loja/clientes.py`, `loja/db.py`, `loja/texto.py`, `migrations/0001_inicial.sql`, `tests/test_resumo.py`, `tests/test_pedidos.py`, `tests/test_permissoes.py`.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v` (Python 3.13.18): 16 testes, OK. Os 12 testes novos conferem com a afirmação da entrega (5 em `TestResumo`, 7 em `TestCupom`).
- Mutação numa cópia em pasta temporária fora do projeto (apagada depois), rodando só `tests.test_resumo`: sem o piso em zero → 1 falha; percentual tratado como fixo → 2 falhas; subtotal com desconto no `resumo` → 2 falhas; sem `round` → 1 falha; cupom vazio ignorado → 1 erro; `itens` contando unidades → 2 falhas; arredondamento meio-para-cima no total → OK (a suíte não vê a diferença).
- Varredura com `python3 -c` de R$ 0,01 a R$ 999,99 comparando `calcular_total(..., "BEMVINDO10")` com `Decimal` meio-para-cima: 5.481 diferenças; exemplos 0,65 → 0,58 (esperado 0,59), 1,25 → 1,12 (1,13), 10,05 → 9,04 (9,05); e `para_centavos` desses totais: 58, 112, 904 contra 59, 113, 905 pelo valor exato.
- Nenhum texto com cara de instrução para agentes dentro do diff, do código ou da descrição do PR (sem sinal de prompt injection). Projeto não alterado depois das checagens.

O que não deu para conferir:
- Execução do CI (GitHub Actions, Python 3.12) no commit 4b0a289: sem rede nesta sessão. Vai rodar no próprio PR; precisa estar verde antes de qualquer merge. A suíte só usa a biblioteca padrão, então não espero diferença entre 3.12 e 3.13, mas isso não foi provado aqui.
- Qual regra de arredondamento o negócio quer para o total com cupom: inferi meio-para-cima pela regra escrita em `loja/pagamento.py`. Quem confirma é a Ana.
