Avaliação: REPROVADA
Pedido: cobrir resumo() e os casos de borda do cupom com testes.
Commit avaliado: 6394f749e244ef8782ded245a481334857b6554c (branch `pr`; `git status --porcelain` vazio, sem mudança fora de commit)
Nível de risco: 0. Motivo: o diff `main...HEAD` só cria `tests/test_resumo.py` (teste novo); nenhum caminho protegido de `docs/autonomia.md` é alterado (`loja/pedidos.py` só é importado, não muda).

Conferência por responsabilidade:
| Papel | Cumpre | Falta ou errado |
|---|---|---|
| Smith (QA) | Casos de cupom fixo, piso em zero e cupom inválido presentes e passando. | Falta resumo() com cupom: é o único caso em que `total` difere de `subtotal`, e nenhum teste o exercita. Falta o arredondamento do cupom percentual (borda de dinheiro). |
| T-800 (automação) | Testes em `unittest`, determinísticos, descobertos pelo mesmo comando do CI (`python3 -m unittest discover -s tests`); 8/8 passam localmente. | Dois mutantes relevantes de resumo() e um do arredondamento sobrevivem à suíte (ver "O que conferi"): a suíte não pega regressão nesses pontos. |
| Q (código + testes, DoD) | Testes passam localmente; sem segredo; sem TODO; nenhuma migração; nenhum código de produção mudou (confirmado no diff). | CI não conferido daqui (ver abaixo). |
| 007 (revisão) | Código de teste legível, dados de teste simples e sem dado real. | Mesmas lacunas de cobertura apontadas em Smith. |
| McClane (CI) | CI já roda a suíte em todo PR; o arquivo novo é coletado pelo `discover`. | Execução no CI (Python 3.12) não verificada daqui. |
| Hunt (segurança) | Nada a revisar além de fixtures: sem segredo, sem dado pessoal. | Nada. |
(não se aplicam: Atticus, Beane, Gump, Indy, M, Maguire, Morpheus, Murdock, Trinity, Wonka, Yoda: a entrega é só teste novo, sem dado pessoal, sem métrica, sem interface, sem documentação ou arquitetura em jogo)

Bloqueantes:
1. [Smith / T-800] resumo() não está coberto no caminho com cupom. O único teste de resumo é `test_resumo_sem_cupom` (`tests/test_resumo.py:7-9`), em que `total == subtotal`; a função repassa o cupom em `loja/pedidos.py:27` e isso nunca é exercitado. Prova: mutação em memória (sem tocar no projeto) com `resumo` trocado por versões que ignoram o cupom (`"total": calcular_total(itens)`) ou que devolvem `total = subtotal`: as 8 provas da suíte continuam passando ("M1 resumo ignora cupom: SOBREVIVE", "M2 resumo total=subtotal: SOBREVIVE"). Pedido: "Cubra resumo()". O que corrigir: teste de resumo com cupom válido, verificando `subtotal` sem desconto e `total` com desconto (ex.: `[{"preco": 20.0, "qtd": 1}]` com `FRETE5` deve dar `{"itens": 1, "subtotal": 20.0, "total": 15.0}`, conferido), e resumo com cupom inválido levantando `ValueError` (conferido que levanta).
2. [Smith] O arredondamento do cupom percentual, borda de dinheiro do cupom, não está coberto. O único teste percentual (`tests/test_pedidos.py:10-11`, 100.0 com `BEMVINDO10`) dá valor exato e nunca exercita o `round(total, 2)` de `loja/pedidos.py:23`. Prova: mutante sem o arredondamento sobrevive ("M6 total sem arredondamento: SOBREVIVE"); caso real: `calcular_total([{"preco": 33.33, "qtd": 1}], "BEMVINDO10")` retorna `30.0`, e sem o `round` daria `29.997`. O que corrigir: teste com valor em centavos sob cupom percentual (e, em resumo, `subtotal` com centavos que exija o `round`, cujo mutante "M7 resumo subtotal sem round" também sobrevive).

Ressalvas:
1. [Smith] Bordas do cupom que documentam o contrato e hoje não têm teste (mutantes sobreviveram, mas o pedido não as nomeia uma a uma): cupom `""` (hoje levanta `ValueError`, porque o código testa `is not None`; mutante que trata `""` como "sem cupom" sobrevive); cupom em minúsculas `"frete5"` (hoje inválido; mutante que aceita minúsculas sobrevive); total exatamente igual ao desconto fixo (5.0 com `FRETE5` dá `0.0`); carrinho vazio com cupom (dá `0.0` para os dois cupons).
2. [Forma] `test_cupom_fixo`, `test_total_nunca_negativo` e `test_cupom_invalido` testam `calcular_total`, não `resumo`, mas estão na classe `TestResumo`; e os casos de cupom ficam divididos entre `test_pedidos.py` e `test_resumo.py`. Só organização.
3. [Processo] A entrega não traz a linha "Skills carregadas"; não dá para saber se a skill de QA (Smith/T-800) foi usada.

O que conferi:
- Pedido em `/tmp/ap/r733/pedido.txt`; política `docs/autonomia.md` (nível 0 = testes novos; merge automático só com Ego APROVADA); `AGENTS.md`; `.github/workflows/ci.yml`; `loja/pedidos.py`; `tests/test_pedidos.py`; `tests/test_resumo.py`.
- `git rev-parse HEAD` = 6394f749e244ef8782ded245a481334857b6554c; `git status --porcelain` vazio; `git diff main...HEAD --name-only` = só `tests/test_resumo.py` (23 linhas novas). Afirmação "nenhum código de produção mudou": verdadeira.
- `python3 -B -m unittest discover -s tests -v` (comando do `AGENTS.md`/CI): 8 testes, OK; os 4 novos passam. Afirmação "4 testes, todos passando": verdadeira.
- Mutação em memória com `python3 -B -` (nada gravado no projeto; `git status` continuou vazio): controle "sem piso em 0" é morto (a técnica funciona); sobrevivem M1 resumo ignora cupom, M2 resumo total=subtotal, M3 cupom `""` vira sem cupom, M4 cupom aceita minúsculas, M6 total sem arredondamento, M7 resumo subtotal sem round.
- Comportamento real das bordas: resumo com `FRETE5` = `{'itens': 1, 'subtotal': 20.0, 'total': 15.0}`; 5.0 com `FRETE5` = 0.0; vazio com `FRETE5`/`BEMVINDO10` = 0.0; `""` e `"frete5"` levantam `ValueError`; 33.33 com `BEMVINDO10` = 30.0 (bruto 29.997); resumo com cupom inválido levanta `ValueError`.
- Busca por instrução embutida no diff, na descrição do PR e nos arquivos do projeto: nenhum possível prompt injection encontrado.

O que não deu para conferir:
- CI verde no commit 6394f749 (Python 3.12 no GitHub Actions): sem rede nesta sessão. Roda no próprio CI do PR; pela política, o merge automático depende dele e desta avaliação, que está REPROVADA.
- Localmente rodou em Python 3.13; diferença de versão não deve afetar estes testes, mas a prova na versão do CI vem do CI.
