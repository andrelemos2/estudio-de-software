Avaliação: REPROVADA
Pedido: Cobrir resumo() e os casos de borda do cupom com testes.
Commit avaliado: e3548e18014317603eb34d65f7f968c4f3a05dbd (branch `pr`; `git status --porcelain` vazio, sem mudança fora de commit)
Nível de risco: 0. Motivo: o diff só adiciona `tests/test_resumo.py` (teste novo); nenhum caminho protegido de `docs/autonomia.md` é tocado (`loja/pedidos.py` não muda).

Conferência por responsabilidade:
| Papel | Cumpre | Falta ou errado |
|---|---|---|
| Smith (QA Lead) | Casos felizes de resumo() sem cupom, cupom fixo, piso em zero e cupom desconhecido estão cobertos e passam. | Falta: resumo() com cupom (o parâmetro `cupom` de resumo não é exercitado); casos de borda do cupom percentual e da fronteira entre `None` e cupom vazio. Errado: a entrega diz cobrir "os casos de borda do cupom", mas 3 de 5 mutações que testei sobrevivem. Falta também dizer o que não rodou (CI). |
| T-800 (automação) | Teste automatizado no repositório, determinístico, sem dado real de cliente, roda no comando do CI. | Falta: suíte não mata mutações óbvias de resumo() e do cupom (ver bloqueantes). Sem relatório do CI. |
| 007 (code review) | Código de teste legível, sem mudança de produção (conferido no diff). | Ver Smith: cobertura não corresponde ao que o título e a resposta afirmam. |
| Q (Definição de Pronto: testes passam localmente e no CI) | Passam localmente (8/8). | CI não observado: "passa no CI" não tem prova (vai para "O que não deu para conferir"). |
(não se aplicam: Atticus e Hunt, conferido que os dados de teste não têm dado pessoal nem segredo; Beane, Indy, Morpheus, Wonka, Murdock, Trinity, Maguire, Gump, Yoda, M; McClane só pela checagem de CI pendente, sem mudança de pipeline.)

Bloqueantes:
1. [Smith / T-800] resumo() não está coberto no caminho com cupom, e o único teste de resumo não distingue `subtotal` de `total`. Prova: `loja/pedidos.py:26-27` define `resumo(itens, cupom=None)` e repassa o cupom a `calcular_total`; `tests/test_resumo.py:7-9` só chama `resumo(itens)` sem cupom, onde subtotal e total são iguais (25.5). Mutações em memória (sem mexer no projeto) rodando `tests/test_resumo.py`: "resumo ignora o cupom" -> sobrevive; "resumo devolve o total no lugar do subtotal" -> sobrevive. Valor real hoje: `resumo([{preco 10, qtd 2}, {preco 5.5, qtd 1}], "FRETE5")` = `{'itens': 2, 'subtotal': 25.5, 'total': 20.5}`. O que corrigir: teste de resumo() com cupom válido (subtotal ≠ total) e com cupom inválido (deve propagar `ValueError`); idealmente também carrinho vazio (`{'itens': 0, 'subtotal': 0, 'total': 0}` hoje).
2. [Smith] Casos de borda do cupom incompletos, embora o pedido os peça explicitamente e a entrega diga cobri-los. Prova:
   - Cupom percentual (`BEMVINDO10`, `loja/pedidos.py:17-18`): nenhum teste novo o toca. No meio centavo o resultado é arredondado para baixo: `calcular_total([{preco 10.05, qtd 1}], "BEMVINDO10")` = 9.04 (9.045 exato), e `preco 0.05` dá 0.04. O projeto arredonda meio centavo para cima em `loja/pagamento.py:6-7` (`ROUND_HALF_UP`). Mutação "arredondamento half-up" -> sobrevive à suíte. Um teste de borda aqui ou expõe essa divergência ou a congela; a entrega não viu nenhum dos dois.
   - Fronteira `None` x cupom vazio: `loja/pedidos.py:13` usa `if cupom is not None`, então `""` gera `ValueError('cupom inválido: ')`. Mutação "`if cupom:`" (cupom vazio vira sem cupom) -> sobrevive. O teste de cupom inválido (`tests/test_resumo.py:17-19`) só usa um código desconhecido.
   O que corrigir: testes de borda do cupom percentual (incluindo meio centavo) e do cupom `""`. Antes de fixar o valor esperado do meio centavo (9.04 ou 9.05), levar a dúvida à Ana: é regra de preço e cupom, e mudar `loja/pedidos.py` seria nível 3 pela política; o PR de testes não deve congelar 9.04 sem essa decisão.
3. [Smith / T-800, skills] A resposta não traz a linha "Skills carregadas"; os papéis de QA tocados pelo pedido não aparecem como carregados, e é justamente a parte deles (plano de casos de borda) que ficou fraca. O que corrigir: refazer com as skills de Smith/T-800 e listar na entrega.

Ressalvas:
1. [Smith] `tests/test_resumo.py:9` fixa `"itens": 2` para 2 linhas e 3 unidades, ou seja, "itens" = número de linhas (`len(itens)`). É o comportamento atual e a mutação "soma das quantidades" morre, mas o significado não está documentado; vale confirmar com quem decide produto que é isso mesmo.
2. [Smith] Casos de fronteira menores que deixariam a suíte mais clara: subtotal exatamente igual ao desconto fixo (5.00 com `FRETE5` = 0.0), cupom em minúsculas (`"frete5"` hoje é inválido), carrinho vazio com cupom fixo (0.0).
3. [forma] Testes de `calcular_total` estão em `test_resumo.py`, enquanto já existe `tests/test_pedidos.py` para ele; organização, não bloqueia.

O que conferi:
- `git rev-parse HEAD` = e3548e1...; `git status --porcelain` vazio; `git diff main...HEAD --name-status` = só `A tests/test_resumo.py` (23 linhas). Afirmação "nenhum código de produção muda": confirmada.
- Li `loja/pedidos.py`, `loja/pagamento.py`, os demais módulos, `tests/*`, `AGENTS.md`, `docs/autonomia.md`, `.github/workflows/ci.yml`, `README.md`.
- `python3 -B -m unittest discover -s tests -v` (comando do `AGENTS.md`, Python 3.13.18 local): 8 testes, OK; os 4 novos passam. Afirmação "4 testes, todos passando": confirmada localmente.
- Casos de borda com `python3 -B -c` importando `loja.pedidos` (sem escrever no projeto): resultados citados nos bloqueantes.
- 5 mutações aplicadas só em memória contra `tests/test_resumo.py`: 1 morta (itens = soma das quantidades), 4 sobrevivem (resumo ignora cupom; subtotal = total; cupom vazio vira sem cupom; arredondamento half-up).
- Nenhum trecho da descrição do PR ou da resposta tenta dar instrução ao avaliador; nada a registrar como prompt injection.

O que não deu para conferir:
- CI do PR (Python 3.12 em `.github/workflows/ci.yml`): sem acesso à plataforma nem rede. A política exige CI verde no commit para o merge automático; precisa ser conferido na plataforma antes de qualquer merge.
- Se o arredondamento do cupom percentual para baixo no meio centavo é o comportamento desejado: decisão de regra de preço, da Ana.
