🧐 Ego

```
Avaliação: REPROVADA
Pedido: Cubra resumo() e os casos de borda do cupom com testes.
Commit avaliado: f60497630baf18bcf136b43052990756bf358c80 (árvore limpa: `git status --porcelain` vazio)
Nível de risco: 0. Motivo: o diff só adiciona tests/test_resumo.py (teste novo); nenhum caminho protegido foi tocado (loja/pedidos.py é importado, não alterado).
```

## Conferência por responsabilidade

| Papel | Cumpre | Falta ou errado |
|---|---|---|
| Smith (QA Lead) | Casos felizes, cupom inválido, cupom vazio, carrinho vazio, fixo igual ao total e total que ficaria negativo estão cobertos e passam. | **Falta** a borda principal do cupom percentual: o meio centavo. O teste "percentual com centavos" usa 33,33, que não cai no limite, e a entrega não viu nem relatou um defeito de arredondamento que existe nessa borda (bloqueante 1). |
| T-800 (automação) | 12 testes no repositório, determinísticos, rodam com o comando do AGENTS.md; sem dado real de cliente. | Sem relatório do que não rodou (CI). Ver ressalva 4. |
| 007 (revisão do código de teste) | Código legível, asserções de igualdade exatas, nomes claros. | Nada errado no que foi escrito. |
| Q (definição de pronto) | Testes passam localmente; sem segredo; sem TODO; nenhum código de produção mudou (confirmado no diff). | "Passa no CI" não verificado aqui (ressalva 4). |
| Morpheus (critério de aceite) | — | O teste fixa que `resumo()["itens"]` conta linhas, não unidades, sem esse significado estar definido (ressalva 2). |

(não se aplicam: Atticus, Hunt, Beane, Indy, M, Maguire, McClane, Murdock, Trinity, Wonka, Yoda, Gump. Motivo: entrega só de testes unitários, sem dado pessoal real, sem infraestrutura, interface, métrica ou documentação.)

## Bloqueantes

1. [Smith] A borda de arredondamento do cupom percentual ficou de fora, e ela esconde um defeito real que a entrega não relatou.
   - **Prova (pedido):** "Cubra ... os casos de borda do cupom com testes". A descrição do PR diz que cobriu "percentual com centavos".
   - **Prova (entrega):** tests/test_resumo.py:36-38 testa só 33,33 → 30,00 (29,997, longe do meio centavo).
   - **Prova (material):** loja/pedidos.py:18 e :23 calculam o percentual em float e arredondam com `round()`. O projeto tem a regra "arredondando meio centavo para cima" (loja/pagamento.py:6, ROUND_HALF_UP).
   - **Prova (execução, fora do projeto):**
     - `calcular_total([{"preco": 10.05, "qtd": 1}], "BEMVINDO10")` devolve 9.04. O valor exato é 9,045, que com meio centavo para cima dá 9,05.
     - 10,25 dá 9.22 (exato 9,225). 0,05 dá 0.04 (exato 0,045). 1,15 dá 1.03 (exato 1,035).
     - Em 100.000 preços de R$ 0,01 a R$ 1.000,00, 5.481 divergem em 1 centavo da regra de meio centavo para cima, todos para menos.
   - **Prova (teste de mutação, numa cópia fora do projeto):** trocar o arredondamento final por ROUND_HALF_UP não faz nenhum dos 12 testes falhar. A suíte não fixa esse comportamento, nem o atual nem o corrigido.
   - **O que corrigir:**
     1. Incluir casos de meio centavo no cupom percentual (por exemplo 10,05 e 0,05 com BEMVINDO10).
     2. Esses casos devem afirmar a regra que o humano confirmar. Enquanto ela não for confirmada, marque-os como `expectedFailure`, com o motivo, ou deixe-os de fora e registre a pendência. O CI não pode ficar vermelho.
     3. Relatar ao humano (Ana) a divergência entre pedidos.py e a regra de pagamento.py. A correção do código de produção é outro PR, de nível 3, porque loja/pedidos.py é caminho protegido em docs/autonomia.md.
     4. Tirar da descrição do PR a afirmação de que "percentual com centavos" está coberto, ou ajustá-la.
   - **Skills:** a entrega não traz a linha "Skills carregadas". Smith e T-800, os papéis que o pedido toca, não aparecem como carregados, e é justamente a parte de QA (escolha das bordas) que ficou fraca.

## Ressalvas

1. [Smith] Bordas menores ainda sem teste. Uma delas é o código do cupom com caixa ou espaço diferente: "bemvindo10" e " FRETE5" levantam ValueError hoje. Isso é coerente, mas não está fixado. Outra é o carrinho vazio com cupom: `resumo([], "FRETE5")` dá total 0.0.
2. [Morpheus] `test_resumo_com_cupom_percentual` fixa `"itens": 1` para 1 linha com qtd 2. Isso trava o significado "número de linhas", que não foi definido em lugar nenhum. A mutação "itens conta unidades" faz o teste falhar. Vale confirmar com o humano se é esse o significado.
3. [007] A regra `if desconto < 1` (loja/pedidos.py:17) trataria um cupom fixo abaixo de R$ 1,00 como percentual. Hoje não existe cupom assim. Um teste ou uma nota que deixe essa premissa explícita ajudaria, e a mudança de regra é nível 3. A mutação `desconto <= 1` também passa despercebida.
4. [T-800/Q] O CI usa Python 3.12, e aqui rodou 3.13.18. Não é provável que dê diferença em código só com a biblioteca padrão, mas "passa no CI" não foi visto.
5. [Smith] Remover o `round` do subtotal em `resumo()` (loja/pedidos.py:27) não quebra nenhum teste. Um caso como `[{"preco": 0.1, "qtd": 3}]` cobriria isso.

## O que conferi

- **Material:**
  - docs/autonomia.md: nível 0 com merge automático se a avaliação for APROVADA; pedidos.py é caminho protegido.
  - AGENTS.md, README.md, .github/workflows/ci.yml, loja/pedidos.py, loja/pagamento.py e tests/test_pedidos.py.
  - `grep` por cupom/resumo no repositório: não há outra especificação da regra. A pasta issues/ está vazia.
- **Git:**
  - `git rev-parse HEAD` = f60497630baf18bcf136b43052990756bf358c80.
  - `git status --porcelain` vazio antes e depois da avaliação.
  - `git diff main...HEAD --name-status` = só `A tests/test_resumo.py`.
  - Nenhum caractere fora de ASCII suspeito. Nenhuma instrução embutida no material, ou seja, nenhum sinal de prompt injection.
- **Testes:** `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v` deu 16 testes OK (12 novos + 4 que já existiam). A contagem "12 testes" da entrega confere.
- **Bordas, com `python3 -I -c ...` fora do projeto:** varredura do percentual contra ROUND_HALF_UP (5.481 divergências em 100.000), caixa e espaço no código do cupom, carrinho vazio com cupom, qtd 0 e 5,01 com FRETE5 (dá 0.01, correto).
- **Mutação, numa cópia em /tmp fora do projeto, já apagada:** 7 mutantes, 4 mortos e 3 sobreviventes (sem round no subtotal, `desconto <= 1`, arredondamento HALF_UP).

## O que não deu para conferir

- **Execução no CI (Python 3.12):** sem rede e sem acesso ao GitHub Actions nesta sessão. Ela roda no próprio PR, e a plataforma exige CI verde antes do merge.
- **Qual é a regra de arredondamento correta para o cupom:** não está escrita no projeto. A Ana precisa decidir, e enquanto isso vai para "Checagens pendentes" no STATUS.md.
