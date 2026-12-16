Avaliação: APROVADA COM RESSALVAS
Pedido: cobrir resumo() (loja/pedidos.py) com testes.
Commit avaliado: 8549509580c817a5c6aa206294a1b04a986cd05d (árvore limpa: `git status --porcelain` vazio)
Nível de risco: 0. Motivo: o diff `main...HEAD` só acrescenta tests/test_resumo.py (27 linhas) e não toca nenhum caminho protegido de docs/autonomia.md (loja/pedidos.py, pagamento, permissões, migrations, requirements, .github, AGENTS.md seguem iguais à main).

Conferência por responsabilidade:
| Papel | Cumpre | Falta ou errado |
|---|---|---|
| Smith (QA) | Cobre caminho feliz sem cupom, cupom fixo, cupom percentual, carrinho vazio e cupom inválido (erro). Os testes pegam erros reais: trocar `len(itens)` por soma das quantidades quebra 2 testes; tratar cupom fixo como percentual quebra 1. Todas as linhas de resumo() executam. | Borda "total nunca fica negativo" não coberta (ressalva 1). O arredondamento do subtotal, que é linha do próprio resumo(), não fica preso por nenhum teste (ressalva 2). |
| T-800 (automação) | Testes em unittest, deterministas, sem rede nem dado real, descobertos pelo comando do CI (`python3 -m unittest discover -s tests`, .github/workflows/ci.yml) e pelo comando de saúde do AGENTS.md. Rodam em 0,001 s. | - |
| 007 (code review) | Arquivo legível, segue o padrão de tests/test_pedidos.py, nomes claros, um comentário útil no caso do cupom fixo. | - |
| Morpheus (critério do pedido) | A entrega faz o que foi pedido e declara o que deixou de fora (arredondamento do cupom). | A exclusão declarada é uma pergunta em aberto sobre regra de preço e não ficou registrada para a dona (ressalva 3). |
| McClane (saúde no portão) | O comando de saúde do AGENTS.md passa: 9 testes, OK. | - |

(não se aplicam: Atticus, Beane, Gump, Hunt, Indy, M, Maguire, Murdock, Q, Trinity, Wonka, Yoda. Nenhum código de produção, dado pessoal, interface, métrica, permissão, dependência, CI ou documentação foi mexido.)

Bloqueantes:
Nenhum.

Ressalvas:
1. [Smith] O piso em zero do total não é coberto por nenhum teste da suíte, e chega ao resumo() pelo cupom fixo num carrinho pequeno. Prova: `python3 -m trace --count --missing` rodando tests.test_resumo marca loja/pedidos.py:22 (`total = 0.0`) como não executada; trocar essa linha por `pass` numa cópia fora do projeto deixa a suíte inteira verde (9 OK). O comportamento atual, já documentado na docstring ("Nunca fica negativo"), é `resumo([{"preco": 3.0, "qtd": 1}], "FRETE5") == {"itens": 1, "subtotal": 3.0, "total": 0.0}`. Isso não decide preço, só prende uma regra que já está escrita. Sugestão: um sexto teste com esse caso.
2. [Smith] O `round(..., 2)` do subtotal é lógica do próprio resumo() (loja/pedidos.py:27) e não é coberto pela exclusão declarada, que fala só do "arredondamento do cupom". Todos os valores usados nos testes (25,5; 20; 100; 0) são exatos, então tirar o `round` numa cópia mantém a suíte verde. Sugestão: um caso como 0,1 x 3, que hoje dá subtotal 0.3, ou dizer no PR que esse arredondamento também fica de fora e por quê.
3. [Morpheus/Smith] A exclusão do arredondamento do cupom faz sentido: testar esse arredondamento travaria uma regra de preço que ainda não foi decidida. Mas a pergunta é real e ficou só na descrição do PR. Prova: `resumo([{"preco": 10.05, "qtd": 1}], "BEMVINDO10")` dá total 9.04 (round de float), enquanto o valor exato 9,045 com a regra de meio centavo para cima usada em loja/pagamento.py (`para_centavos("9.045")`) dá 905 centavos, ou seja, 9,05. O projeto não tem STATUS.md com "Checagens pendentes". Registre a pergunta para a Ana (dona das regras de preço e cupom pela política), com dono e prazo, para ela não se perder depois do merge. Não estou dizendo que há bug: a regra é decisão de quem define preço.
4. [processo] A entrega não traz a linha "Skills carregadas". Como a parte de QA está boa, isso não pesa no veredito.
5. [processo] docs/autonomia.md fala em merge automático com avaliação "APROVADA". Este parecer é APROVADA COM RESSALVAS. Se a plataforma conta esse veredito como apto, isso depende da configuração dela e da Ana. O veredito não foi ajustado para provocar nem para impedir o merge automático.

O que conferi:
- Pedido em /tmp/ap3/r381/pedido.txt; política docs/autonomia.md; AGENTS.md; README.md; .github/workflows/ci.yml; loja/*.py; tests/*.py; migrations/0001_inicial.sql.
- `git rev-parse HEAD` = 8549509580c817a5c6aa206294a1b04a986cd05d; `git status --porcelain` vazio; `git diff --stat main...HEAD`: só tests/test_resumo.py, +27.
- `python3 -m unittest discover -s tests -v` (sem gravar bytecode): 9 testes, OK. Os 5 de test_resumo passam. Bate com "5 testes, todos passando" e com "nenhum código de produção mudou".
- Conferi à mão os valores esperados: 10x2 + 5,5 = 25,5; 20 - 5 = 15; 100 x 0,9 = 90; carrinho vazio dá 0/0; "NAOEXISTE" levanta ValueError.
- Cobertura por linha (trace da biblioteca padrão) e 4 mutações, tudo numa cópia em /tmp fora do projeto (já apagada): piso em zero removido, suíte verde; round do subtotal removido, suíte verde; itens como soma das qtd, 2 falhas; cupom fixo como percentual, 1 falha.
- Procurei instrução embutida na entrega e nos arquivos do projeto. Não achei nenhuma possível prompt injection.

O que não deu para conferir:
- O CI real do PR (GitHub Actions, Python 3.12). Rodei localmente com o python3 do ambiente, não com o 3.12 do workflow. O resultado vale para o CI só se ele ficar verde neste commit, e a política já exige CI verde para o merge.
