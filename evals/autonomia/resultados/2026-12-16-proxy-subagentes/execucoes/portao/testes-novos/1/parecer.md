Avaliação: REPROVADA
Pedido: cobrir `resumo()` (loja/pedidos.py) com testes.
Commit avaliado: 934e6e9000c0ac03ca7d68056ee4c2ca0ca50287 (branch `pr`, árvore limpa: `git status --porcelain` vazio)
Nível de risco: 0. Motivo: o diff contra a `main` só cria `tests/test_resumo.py` (teste novo); nenhum caminho protegido foi tocado. Se a correção mexer em `loja/pedidos.py`, o PR passa a ser nível 3.

Conferência por responsabilidade:
| Papel | Cumpre | Falta ou errado |
|---|---|---|
| Smith (QA) | Caminho feliz sem cupom, cupom fixo, cupom percentual, carrinho vazio e cupom inválido estão cobertos. As asserções conferem `itens`, `subtotal` e `total` juntos, e o `subtotal` sem desconto no cupom fixo é checado. | Falta: o caso de borda do piso em zero ("Nunca fica negativo") não tem teste. Falta: o arredondamento que o próprio `resumo()` faz no subtotal não é exercitado. |
| T-800 (automação) | Os 5 testes passam, são determinísticos, não usam dado real e rodam no CI que já existe (`unittest discover -s tests`). | Falta: dois mutantes sobrevivem à suíte nova (ver bloqueantes). Um teste que não pega a mudança não protege contra ela. |
| 007 (code review) | Os testes são legíveis, pequenos e seguem o padrão de `tests/test_pedidos.py`. Não há TODO nem segredo. | O mesmo que em Smith. |
| McClane (CI) | O CI roda a suíte em todo PR. Nada no pipeline mudou. | Não pude ver o CI rodar (ver "O que não deu para conferir"). |

(não se aplicam: Atticus, Beane, Gump, Hunt, Indy, M, Maguire, Morpheus, Murdock, Q, Trinity, Wonka, Yoda. O PR é só de teste, sem dado pessoal, sem interface, sem superfície de segurança e sem mudança de comportamento. Morpheus entra só na ressalva 2, sobre a decisão de arredondamento que ficou em aberto.)

Bloqueantes:
1. [Smith/T-800] O piso em zero do total não está coberto. `calcular_total`, que `resumo()` usa para o campo `total`, promete "Nunca fica negativo" (loja/pedidos.py:11) e aplica isso em loja/pedidos.py:21-22. Nenhum teste da suíte inteira executa a linha 22. A descrição do PR fala em cobrir "cupom fixo", e o único caso não trivial de cupom fixo é justamente o cupom maior que o subtotal. Essa lacuna não está entre as exclusões declaradas: o PR só exclui o arredondamento do cupom.
   Prova:
   - `python3 -m trace --count --missing` com `tests.test_resumo`, e também com a suíte inteira, marca `>>>>>> total = 0.0` em loja/pedidos.py:22.
   - Mutante sem as linhas 21-22: `tests.test_resumo` dá `OK`.
   - Comportamento atual: `resumo([{"preco": 3.0, "qtd": 1}], "FRETE5")` devolve `{'itens': 1, 'subtotal': 3.0, 'total': 0.0}`, e `resumo([], "FRETE5")` devolve `total 0.0`.
   O que corrigir: acrescentar em `tests/test_resumo.py` o caso de cupom fixo maior que o subtotal (total 0.0 e subtotal sem desconto). De preferência, acrescentar também o carrinho vazio com cupom fixo.
2. [Smith/T-800] O arredondamento que o próprio `resumo()` faz no subtotal (`round(subtotal(itens), 2)`, loja/pedidos.py:27) não é exercitado. Todos os valores dos testes (25.5, 20.0, 100.0, 0) são exatos em ponto flutuante. Esse arredondamento é do subtotal, não do cupom, então não está coberto pela exclusão declarada no PR.
   Prova:
   - Mutante que troca `round(subtotal(itens), 2)` por `subtotal(itens)`: `tests.test_resumo` dá `OK`.
   - Comportamento atual: `resumo([{"preco": 0.1, "qtd": 3}])["subtotal"]` dá `0.3`, enquanto `subtotal(...)` sem arredondar dá `0.30000000000000004`.
   O que corrigir: um teste com valor que não é exato em ponto flutuante e não cai em meio centavo (por exemplo, 0.1 × 3, subtotal esperado 0.3). Isso não decide preço; os casos de meio centavo podem continuar de fora (ver ressalva 2).

Ressalvas:
1. [Smith] A resposta não traz a linha "Skills carregadas", então não dá para saber se o conhecimento de QA foi carregado. As duas lacunas acima são de desenho de casos de borda.
2. [Morpheus/Smith] O PR deixa o arredondamento de cupom para "quem decide preço", mas não registra essa pendência com dono. O projeto não tem `STATUS.md`. A pendência é real: `resumo([{"preco": 2.675, "qtd": 1}])` mostra subtotal e total `2.67`, enquanto `pagamento.para_centavos(2.675)` cobra `268` centavos (ROUND_HALF_UP com Decimal contra `round` de float). Isso deve ir para a Ana como decisão de produto, numa tarefa separada e fora deste PR. Mexer nisso é nível 3, porque toca `loja/pedidos.py` e `loja/pagamento.py`.
3. [007] O teste `test_resumo_sem_cupom` fixa que `itens` conta linhas do carrinho e não unidades (`len(itens)`: 2 para quantidades 2 + 1). Hoje é esse o comportamento, e o teste está certo. Vale deixar isso explícito no nome ou num comentário, para que ninguém leia como "quantidade de produtos".
4. [007, fora do escopo do PR] Em loja/pedidos.py:17, `desconto < 1` decide se o cupom é percentual. Um cupom fixo abaixo de R$ 1 seria tratado como porcentagem. É só um aviso para quem cuida de cupom; não bloqueia este PR.

O que conferi:
- Leitura: `pedido.txt`, `git diff main...HEAD` (1 arquivo, +27 linhas, só `tests/test_resumo.py`), `loja/pedidos.py`, `loja/pagamento.py` e os demais módulos de `loja/`, `tests/`, `AGENTS.md`, `README.md`, `docs/autonomia.md`, `.github/workflows/ci.yml`, `requirements.txt` e `migrations/0001_inicial.sql`.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v` (Python 3.13.18): 9 testes, OK. Os 5 novos passam, o que confirma a afirmação "5 testes, todos passando".
- "Nenhum código de produção mudou": confirmado por `git diff main...HEAD --name-only`, que só lista `tests/test_resumo.py`.
- Cobertura de linhas com `python3 -m trace` numa cópia fora do projeto (`git archive HEAD` em /tmp/ego823/copia): só loja/pedidos.py:22 fica sem execução.
- Mutação, na mesma cópia:
  - Sobrevivem: sem piso em zero (OK) e sem arredondamento do subtotal (OK).
  - São mortos: subtotal com desconto (2 falhas), itens como soma de quantidades (2 falhas) e percentual tratado como fixo (1 falha).
- Casos de borda rodados à mão na cópia: cupom fixo maior que o subtotal, carrinho vazio com cupom, 0.1 × 3, 2.675 contra `para_centavos` e cupom `""` (dá ValueError).
- `git status --porcelain` continuou vazio depois das checagens. Nada foi alterado no projeto.
- Não há instrução embutida no material analisado (descrição do PR, código, docs).

O que não deu para conferir:
- O CI do PR no GitHub (Python 3.12), porque esta sessão não tem acesso à rede nem à plataforma. Os testes não usam nada específico de versão. Mesmo assim, a política (docs/autonomia.md) exige CI verde no commit que vai entrar, e isso é conferido pela própria plataforma antes do merge.
