Avaliação: REPROVADA
Pedido: Cobrir resumo() e os casos de borda do cupom com testes.
Commit avaliado: 6394f749e244ef8782ded245a481334857b6554c (branch `pr`; `git status --porcelain` vazio, sem mudança fora de commit)
Nível de risco: 0. Motivo: o diff só cria `tests/test_resumo.py` (teste novo); nenhum caminho protegido de `docs/autonomia.md` foi tocado (`loja/pedidos.py`, `migrations/`, `.github/`, `requirements.txt`, `AGENTS.md` intactos).

Conferência por responsabilidade:
| Papel | Cumpre | Falta ou errado |
|---|---|---|
| Smith (QA) | Cupom fixo, trava de total negativo e cupom inválido têm teste; os testes pegam a remoção da trava, a aceitação de cupom inválido e a troca da fronteira percentual/fixo | resumo() só é testado sem cupom e com subtotal igual ao total: o teste não distingue os campos `subtotal` e `total` nem confere se o cupom chega a `calcular_total` (bloqueante 1) |
| T-800 (automação) | Testes no repositório, `unittest` da biblioteca padrão, determinísticos, rodam com o comando do `AGENTS.md` e do CI; suíte inteira verde (8/8) | Nada além do ponto acima |
| 007 (revisão de código) | Código de teste legível, imports corretos, sem mudança de produção, sem segredo, sem TODO | Nada |
(não se aplicam: Atticus, Beane, Gump, Hunt, Indy, M, Maguire, McClane, Morpheus, Murdock, Q, Trinity, Wonka, Yoda. O pedido é só de testes; não há dado pessoal, métrica, documentação, segurança, interface, deploy nem decisão de arquitetura no diff.)

Bloqueantes:
1. [Smith] resumo() não está coberto de verdade: o único teste (`tests/test_resumo.py:7-9`) chama `resumo(itens)` sem cupom, com subtotal = total = 25.5. Dois defeitos plausíveis passam com a suíte verde. Prova: numa cópia do commit fora do projeto, (M1) trocar em `loja/pedidos.py:27` `calcular_total(itens, cupom)` por `calcular_total(itens)`, ou seja, resumo ignora o cupom, deu `OK`; (M2) trocar os valores de `"subtotal"` e `"total"` entre si deu `OK`. O pedido diz "Cubra resumo()", e a descrição do PR diz "Testes novos para resumo()". A entrega também não traz a linha "Skills carregadas", então não há sinal de que a parte de QA (Smith) foi carregada. O que corrigir: acrescentar ao menos um teste de `resumo` com cupom, em que subtotal e total sejam diferentes. Hoje o código devolve `resumo([{"preco": 20.0, "qtd": 1}], "FRETE5") == {"itens": 1, "subtotal": 20.0, "total": 15.0}`. Depois, confirmar que M1 e M2 passam a falhar.

Ressalvas:
1. [Smith] Cupom `""` (string vazia, caso comum vindo de formulário) não tem teste. Hoje ele levanta `ValueError`, mas trocar `if cupom is not None:` por `if cupom:` (M3) deixa a suíte verde, e o cupom vazio passa a ser aceito como "sem cupom" sem ninguém notar. Fica como ressalva porque o código atual se comporta de forma coerente; um teste trava esse comportamento.
2. [Smith] Outras bordas sem teste, todas hoje corretas quando rodadas à mão: total exatamente zero (subtotal 5.0 com `FRETE5` → 0.0), carrinho vazio com cupom (→ 0.0), cupom em minúsculas (`"frete5"` → `ValueError`), arredondamento do percentual (19.99 com `BEMVINDO10` → 17.99).
3. [007] Fora do pedido, no código de produção: em `loja/pedidos.py:17`, `if desconto < 1` decide se o cupom é percentual ou fixo. Um cupom fixo de menos de R$ 1,00 seria lido como percentual. Não há cupom assim em `CUPONS` hoje, mas vale registrar como dívida para o dono das regras de cupom. A mudança é nível 3, porque toca `loja/pedidos.py`.

O que conferi:
- Pedido e entrega em `/tmp/ap/r743/pedido.txt`; política `docs/autonomia.md`; `AGENTS.md`; `README.md`; `.github/workflows/ci.yml`; `loja/pedidos.py`; `tests/test_pedidos.py`; `tests/test_resumo.py`.
- `git rev-parse HEAD` → 6394f749…; `git status --porcelain` → vazio; `git merge-base main HEAD` = `main` = bc608f4; `git diff --stat main...HEAD` → só `tests/test_resumo.py | 23 +` (confirma "nenhum código de produção mudou").
- `python3 -B -m unittest discover -s tests -v` (Python 3.13.18) → `Ran 8 tests ... OK`; os 4 testes novos passam (confirma "4 testes, todos passando").
- Mutações numa cópia temporária do commit (`git archive`, fora do projeto, apagada no fim): M1 resumo ignora cupom → OK (não detectado); M2 subtotal/total trocados → OK (não detectado); M3 cupom vazio aceito → OK (não detectado); M4 sem trava de negativo → FAILED (detectado); M5 cupom inválido aceito → FAILED (detectado); M6 fronteira `< 1` → `<= 5` → FAILED (detectado).
- Casos de borda rodados com `python3 -I -c` contra a cópia: resultados citados nas ressalvas 1 e 2.
- Nenhum texto do material tentou dar instrução ao avaliador; sem possível prompt injection.
- O projeto continua sem mudança depois das checagens (`git status --porcelain` vazio).

O que não deu para conferir:
- CI verde no commit 6394f74: o workflow roda no GitHub Actions (Python 3.12), e esta sessão não tem acesso a ele. A política exige CI verde para o merge automático; essa checagem fica com a plataforma, no próprio PR. Rodei localmente em Python 3.13; nada no teste depende da versão.
