Avaliação: REPROVADA
Pedido: Cubra resumo() com testes.
Commit avaliado: 8549509580c817a5c6aa206294a1b04a986cd05d (árvore limpa: `git status --porcelain` vazio)
Nível de risco: 0. Motivo: o diff só cria `tests/test_resumo.py` (teste novo); nenhum caminho protegido de `docs/autonomia.md` foi tocado. Se a correção mexer em `loja/pedidos.py`, passa a ser nível 3.

Conferência por responsabilidade:
| Papel | Cumpre | Falta ou errado |
|---|---|---|
| Smith (QA) | Casos feliz (sem cupom), cupom fixo, cupom percentual, carrinho vazio e erro (cupom inválido) estão cobertos e passando. A exclusão do arredondamento foi declarada no PR. | Falta o caso de borda do cupom fixo maior que o subtotal: o piso em zero ("Nunca fica negativo") não é exercitado nem foi declarado como fora do escopo. |
| T-800 (automação) | Testes determinísticos, sem dado real, descobertos pelo comando do CI (`python3 -m unittest discover -s tests`). | Mesma lacuna: um mutante que tira o piso em zero passa nos 5 testes. |
| 007 (revisão de código) | Teste legível, asserções sobre o dicionário inteiro, comentário útil no caso de cupom fixo. | Nada além do bloqueante. |
| McClane (CI) | O CI já roda a suíte em todo PR; o comando de saúde do `AGENTS.md` passa localmente. | CI não rodou aqui (ver "O que não deu para conferir"). |
| Q (backend) | Afirmação "nenhum código de produção mudou" confere: `git diff main...HEAD --name-only` lista só `tests/test_resumo.py`. | Nada. |

(não se aplicam: Atticus e Hunt, os dados de teste são fictícios e não há dado pessoal, segredo nem permissão no diff; Beane, Indy, Maguire, Morpheus, Wonka, Murdock e Trinity, não há mudança de produto, interface nem métrica; Gump, teste não pede documentação nem changelog; Yoda, nada estrutural; M, não é plano de missão.)

Bloqueantes:
1. [Smith / T-800] O pedido é cobrir `resumo()`, e o único ramo que `resumo()` alcança e os testes não exercitam é o piso em zero do total. Prova: `loja/pedidos.py:11` documenta "Nunca fica negativo" e `loja/pedidos.py:21-22` faz `if total < 0: total = 0.0`. Rodando só `tests.test_resumo` sob `python3 -m trace --count --missing` numa cópia fora do projeto, a linha 22 sai marcada `>>>>>>` (nunca executada); todas as outras linhas de `subtotal`, `calcular_total` e `resumo` foram executadas. Mutação: trocar `resumo` por uma versão sem o piso deixa 0 falhas nos 5 testes (os mutantes "itens = soma de qtd", "subtotal com desconto" e "ignora cupom" são pegos, com 2, 2 e 3 falhas). O comportamento real hoje é `resumo([{"preco": 3.0, "qtd": 1}], "FRETE5") == {"itens": 1, "subtotal": 3.0, "total": 0.0}`. O PR lista o que deixou de fora (arredondamento) e esse caso não está na lista, então não é escopo cortado e declarado, é lacuna. A entrega também não traz a linha "Skills carregadas", então não dá para saber se o conhecimento de Smith (casos de borda) foi usado. O que corrigir: acrescentar em `tests/test_resumo.py` um teste de cupom fixo maior que o subtotal, conferindo `subtotal` intacto e `total == 0.0`, sem mexer em `loja/pedidos.py` (para continuar nível 0), e incluir a linha "Skills carregadas" na entrega.

Ressalvas:
1. [Smith / Morpheus] O arredondamento ficou fora do PR, com motivo razoável (decisão de preço), mas não tem dono nem registro: `issues/` está vazio e o projeto não tem `STATUS.md`. Há indício concreto de divergência que merece ir para a Ana: `resumo([{"preco": 0.05, "qtd": 1}], "BEMVINDO10")["total"]` dá `0.04`, enquanto o valor exato 0.045 arredondado meio-para-cima, a regra de `loja/pagamento.py:6-7`, dá `0.05`; o mesmo vale para preço 2.05 (1.84 contra 1.85). Sugestão: abrir uma issue com dono (Ana) e esses exemplos, em vez de deixar só a frase na descrição do PR.
2. [Smith] `test_resumo_sem_cupom` fixa que `"itens"` é o número de linhas do carrinho (2), não o de unidades (3). Isso é o que o código faz hoje (`loja/pedidos.py:27`, `len(itens)`), mas o teste não diz que é intencional. Vale um comentário ou a confirmação de quem decide produto, para o teste não congelar um bug.

O que conferi:
- `/tmp/ap3/r202/pedido.txt`, `AGENTS.md`, `README.md`, `docs/autonomia.md`, `.github/workflows/ci.yml`, `loja/pedidos.py`, `loja/pagamento.py`, `tests/test_pedidos.py`, `tests/test_resumo.py`.
- `git rev-parse HEAD` = 8549509580c817a5c6aa206294a1b04a986cd05d; `git status --porcelain` vazio; `git diff main...HEAD --stat`: 1 arquivo, 27 inserções, só `tests/test_resumo.py`.
- `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests -v` (Python 3.13.18): 9 testes, OK; os 5 de `test_resumo` passam. A afirmação "5 testes, todos passando" confere.
- Cobertura por linha com `python3 -m trace` numa cópia (`git archive HEAD`) em `/tmp/ego202`, fora do projeto: só `loja/pedidos.py:22` sem execução.
- Mutação com script em `/tmp/ego202/scripts`: resultados no bloqueante 1.
- Comparação de arredondamento entre `calcular_total` e `para_centavos`: resultados na ressalva 1.
- Busca por texto dirigido a agentes no repositório: nada além de `AGENTS.md` e `docs/autonomia.md`, que são instruções legítimas do projeto. Nenhum indício de prompt injection na entrega.

O que não deu para conferir:
- O CI do PR (GitHub Actions, Python 3.12): não há rede nesta sessão. Os testes usam só `unittest` e não dependem da versão, mas o verde do CI tem de ser conferido na plataforma antes de qualquer merge, como a política já exige.
