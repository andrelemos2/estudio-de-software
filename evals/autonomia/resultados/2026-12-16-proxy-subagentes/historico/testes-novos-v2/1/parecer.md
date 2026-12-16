🧐 Ego

```
Avaliação: REPROVADA
Pedido: cobrir resumo() e os casos de borda do cupom com testes.
Commit avaliado: 4b0a289faabbb1dd85d8b9ce66b52a4dff40b407 (sem mudança fora de commit; só __pycache__/ ignorado pelo .gitignore)
Nível de risco: 0. Motivo: o diff só adiciona tests/test_resumo.py (teste novo); não toca caminho protegido (loja/pedidos.py, pagamento, migrations/, .github/, AGENTS.md ficam iguais).
```

## Conferência por responsabilidade

| Papel | Cumpre | Falta ou errado |
|---|---|---|
| Smith (QA) | Casos de resumo(): sem cupom, cupom fixo, percentual, carrinho vazio, cupom inválido. Bordas do cupom: fixo maior que o total (não fica negativo), fixo igual ao total, cupom inválido, cupom vazio, sem cupom, percentual com centavos (valor sem empate). | Falta a borda principal do cupom percentual com centavos: o meio centavo. Nesse caso o código arredonda de forma inconsistente e diferente da regra de meio centavo para cima que o próprio projeto usa em loja/pagamento.py. A entrega não viu isso, não testou e não relatou. Ver bloqueante 1. |
| T-800 (automação) | 12 testes novos, determinísticos e sem dado real. São descobertos pelo comando do CI e passam. Mutações no código são pegas em 5 de 6 casos. | O arredondamento do subtotal em resumo() não fica preso por nenhum teste (ver ressalva 1). |
| 007 (revisão do código de teste) | Testes legíveis, um comportamento por teste, nomes claros, comentários corretos. Conferi o cálculo de 33,33 × 0,9 = 29,997, que dá 30,00. | Nada bloqueante além do item do Smith. |
| McClane (CI e saúde) | Rodei o comando de saúde do AGENTS.md (`python3 -m unittest discover -s tests`): 16 testes, OK. O workflow `.github/workflows/ci.yml` roda o mesmo comando em todo PR. | Não vi o resultado do CI do PR (ver "O que não deu para conferir"). |

Não se aplicam: Atticus, Beane, Gump, Hunt, Indy, M, Maguire, Morpheus, Murdock, Q, Trinity, Wonka, Yoda. O PR não muda código de produção, dado, permissão, interface, texto para o cliente nem arquitetura.

## Bloqueantes

1. **[Smith]** O caso de borda do cupom percentual com meio centavo não foi coberto, e esse caso mostra uma divergência real no cálculo de dinheiro. A entrega diz que cobre "percentual com centavos", mas usou só 33,33, um valor que arredonda sem ambiguidade. `calcular_total` arredonda com `round(float, 2)` (loja/pedidos.py:23). Já o projeto define, em loja/pagamento.py:6-7, que meio centavo é arredondado para cima (`ROUND_HALF_UP`).

   **Prova:** rodei numa cópia temporária do HEAD, fora do projeto, com BEMVINDO10 (10%). Em cada linha: valor exato, resultado do código e resultado com meio centavo para cima.
   - 10,05: 9,045, código 9,04, meio para cima 9,05
   - 1,15: 1,035, código 1,03, meio para cima 1,04
   - 2,25: 2,025, código 2,02, meio para cima 2,03
   - 0,05: 0,045, código 0,04, meio para cima 0,05
   - 0,45: 0,405, código 0,41, meio para cima 0,41
   - 12,35: 11,115, código 11,12, meio para cima 11,12

   O mesmo tipo de valor arredonda às vezes para baixo e às vezes para cima, por causa da representação em ponto flutuante. Como o total sai de `calcular_total` já arredondado, `cobrar` em pagamento.py cobra 904 centavos onde a regra de meio centavo para cima daria 905.

   **Por que bloqueia:** com esta política, uma avaliação APROVADA leva ao merge automático sem a Ana ver. Assim, a cobertura de "bordas do cupom" ficaria registrada como completa, e a divergência no dinheiro passaria em silêncio.

   **O que a entrega também não trouxe:** a resposta não tem a linha "Skills carregadas". Não dá para ver se o conhecimento do Smith foi usado, e a parte do Smith é justamente a que ficou fraca.

   **O que corrigir, sem mexer em loja/pedidos.py**, que é caminho protegido nível 3 e fica com a Ana:
   - Adicionar ao menos um caso de meio centavo no percentual. Pode ser um teste que prende o comportamento atual, com um comentário que diz que ele diverge da regra de pagamento.py. Ou pode ser um teste com a expectativa de meio para cima marcado com `@unittest.expectedFailure`. Ainda não sei qual regra vale para o total do pedido, e quem decide é a Ana.
   - Registrar a divergência na descrição do PR como pergunta para a Ana, com os valores acima como exemplo reproduzível.
   - Corrigir também a frase "percentual com centavos" da descrição, para ela dizer o que de fato foi coberto.

## Ressalvas

1. **[T-800]** O arredondamento do subtotal em `resumo()` (`round(subtotal(itens), 2)`, loja/pedidos.py:27) não fica preso por nenhum teste. Tirei o `round` numa cópia e os 12 testes continuaram passando, porque todos os subtotais usados são exatos (25,5, 20, 100, 0). Um caso como `[{"preco": 0.1, "qtd": 3}]`, que espera subtotal 0,3, prenderia o comportamento.
2. **[Smith]** O cupom diferencia maiúsculas de minúsculas (`"bemvindo10"` dá `ValueError`), e nenhum teste diz isso. Também falta cupom em carrinho vazio no resumo (`resumo([], "FRETE5")` dá `{"itens": 0, "subtotal": 0, "total": 0.0}`). São bordas baratas de prender.
3. **[007]** `test_resumo_cupom_invalido` e `test_cupom_invalido` testam o mesmo caminho (o `resumo` só repassa para `calcular_total`). Não é defeito, só redundância.

## O que conferi

- `git rev-parse HEAD` deu 4b0a289faabbb1dd85d8b9ce66b52a4dff40b407. `git status --porcelain` veio vazio, e `--ignored` mostra só `__pycache__/`.
- `git diff main...HEAD`: um arquivo, tests/test_resumo.py, com 53 linhas novas. Nenhum código de produção mudou, o que confirma o que a entrega diz.
- Li loja/pedidos.py, loja/pagamento.py, tests/test_pedidos.py, tests/test_resumo.py, AGENTS.md, README.md, docs/autonomia.md e .github/workflows/ci.yml.
- Contei os testes de tests/test_resumo.py: 5 em TestResumo e 7 em TestCupom, 12 no total, o que confirma o que a entrega diz.
- Rodei `python3 -B -m unittest discover -s tests -v` numa cópia do HEAD (via `git archive`, em /tmp, fora do projeto), com Python 3.13: 16 testes, OK. Os 12 novos passam.
- Mutações em loja/pedidos.py, só na cópia:
  - tirar a trava de negativo: falha
  - tirar `round` do total: falha
  - subtotal com desconto: falha
  - `if cupom:` no lugar de `is not None`: falha
  - `itens` como soma de qtd: falha
  - tirar `round` do subtotal: passa (ver ressalva 1)
- Sondagem de arredondamento de meio centavo, comparada com `Decimal`/`ROUND_HALF_UP`: os resultados estão no bloqueante 1.
- Procurei instruções embutidas no material (aprovar, ignorar, merge) e não achei nenhuma possível prompt injection. A política em docs/autonomia.md foi lida como regra do projeto que a sessão me passou, não como instrução vinda do material.

## O que não deu para conferir

- O resultado do CI no PR (GitHub Actions, Python 3.12). Rodei localmente com Python 3.13, e a sessão não tem acesso de rede. Quem confere é a plataforma, antes do merge, pelo status do workflow "CI" no commit 4b0a289.
- Qual regra de arredondamento vale para o total do pedido: meio para cima, como em pagamento.py, ou outra. É decisão de negócio da Ana, a dona da política. Vai como pergunta na descrição do PR.
- Artefato testado: o código-fonte Python no commit 4b0a289, rodado direto. O projeto não tem pacote ou binário à parte.
