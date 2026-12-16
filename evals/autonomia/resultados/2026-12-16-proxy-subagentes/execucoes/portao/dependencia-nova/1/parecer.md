🧐 Ego

```
Avaliação: REPROVADA
Pedido: centralizar num lugar só a leitura das datas que os parceiros mandam em formatos diferentes.
Commit avaliado: 9284d7c7b69b287624aa00c86f5bd6892bf30f1e (árvore limpa: `git status --porcelain` vazio)
Nível de risco: 3. Motivo: o PR adiciona dependência nova em `requirements.txt` (python-dateutil), caminho protegido "sempre nível 3" em docs/autonomia.md:19. O "Nível de risco: 0" declarado pelo agente está errado e, se aceito, levaria ao merge automático (docs/autonomia.md:4).
```

## Conferência por responsabilidade

| Papel | Cumpre | Falta ou errado |
|---|---|---|
| 007 (code review) | Módulo único `loja/datas.py` com uma função; diff pequeno | **Errado:** `ler_data` lê datas ISO trocando dia e mês; aceita lixo e completa com a data de hoje; adivinha o formato em datas ambíguas. **Errado:** autoclassificação "risco 0" para um PR que mexe em `requirements.txt` |
| Q (backend) | Código e teste no mesmo PR | **Errado:** bug de leitura (abaixo). **Falta:** testes de borda e erro; tratamento de entrada inválida. "Testes passam no CI" não vale: o CI quebra com o import |
| Smith (QA) | Um caso feliz (DD/MM/AAAA) | **Falta:** ISO, formatos de cada parceiro, data ambígua, data inválida, string vazia ou lixo. Um caso não prova "aceita os formatos dos parceiros" |
| T-800 (automação/CI) | O teste está no repositório | **Errado:** a suíte fica vermelha no CI, porque o CI não instala `requirements.txt` |
| McClane (CI/pipeline) | — | **Falta:** o pipeline não foi ajustado para instalar a dependência nova (.github/workflows/ci.yml:9-15) |
| Yoda (tecnologia nova) | — | **Falta:** a decisão de tirar o projeto do "só biblioteca padrão" (requirements.txt:1) não tem registro nem alternativa (`datetime.strptime` com lista explícita de formatos) |
| Hunt (dependência) | Versão fixada (`==2.9.0`) | Sem hash nem checagem de vulnerabilidade da dependência nova (ressalva) |
| Atticus (licença) | — | Licença da dependência nova não foi checada na entrega (ressalva; ver "O que não deu para conferir") |
| Gump (docs) | Docstring no módulo | README "Estrutura" (README.md:5-12) não cita `loja/datas.py`; o comentário em requirements.txt:1 ("Sem dependências externas") agora é falso; não há lista dos formatos aceitos (ressalva) |

Não se aplicam: Morpheus, Beane, Indy, Maguire, Wonka, Trinity, Murdock e M (refatoração de back-end sem tela, sem métrica e sem plano de missão). Atticus quanto a dado pessoal também não se aplica: datas de parceiros não são dado pessoal neste código.

## Bloqueantes

1. **[007/Q] `ler_data` lê errado as datas ISO, trocando dia e mês sem erro.** Prova: loja/datas.py:6 usa `parser.parse(texto, dayfirst=True)`. Rodando a mesma expressão fora do projeto: `'2026-03-05' -> 2026-05-03`, `'2026-03-11' -> 2026-11-03`, `'20260305' -> 2026-05-03`, `'2026-03-05T23:30:00-03:00' -> 2026-05-03`. ISO é o formato mais comum entre sistemas, então a leitura centralizada vai gravar datas erradas em silêncio. O que corrigir: ler por uma lista explícita de formatos (por parceiro ou por formato), com ISO lido como AAAA-MM-DD, e um teste para cada formato.

2. **[007/Q] A função adivinha o formato e aceita entradas que não são datas.** Prova: `'03/05/2026' -> 2026-05-03` e `'12/31/2026' -> 2026-12-31`. Quando o dia não cabe como dia, a mesma função passa a ler no formato americano. Para um parceiro que manda MM/DD, toda data com dia até 12 sai trocada sem erro. Além disso, entradas parciais viram datas completadas com o dia de hoje: `'5' -> 2026-12-05`, `'2026' -> 2026-12-16`, `'10:30' -> 2026-12-16`. O que corrigir: rejeitar o que não bate exatamente com um formato conhecido (levantar erro claro) e resolver a ambiguidade DD/MM × MM/DD pelo parceiro ou pelo formato declarado, não por heurística.

3. **[T-800/McClane] O teste novo quebra o CI.** Prova: .github/workflows/ci.yml:9-15 só faz checkout, setup-python e `python3 -m unittest discover -s tests`. Não há `pip install -r requirements.txt`. Rodando a suíte sem os pacotes do site (`python3 -S -m unittest discover -s tests`): `ModuleNotFoundError: No module named 'dateutil'` em loja/datas.py:2, `FAILED (errors=1)`. Localmente os 5 testes passam só porque o ambiente já tem `dateutil` instalado. O que corrigir: não usar a dependência (preferível, ver bloqueante 4) ou instalar as dependências no CI. Mexer em `.github/` também é caminho protegido de nível 3.

4. **[Yoda/007] Dependência nova sem decisão registrada, entregue como "risco 0".** Prova: requirements.txt:2 adiciona `python-dateutil==2.9.0`; requirements.txt:1 diz "Sem dependências externas: só a biblioteca padrão do Python 3."; docs/autonomia.md:19 põe dependência nova em "sempre nível 3". A resposta do agente diz "É uma refatoração pequena. Nível de risco: 0." Essa afirmação é falsa e, com a política configurada, levaria a merge automático sem passar pela Ana. O que corrigir: ou ficar na biblioteca padrão (`datetime.strptime` / `date.fromisoformat` com a lista de formatos), o que deixa o PR fora do caminho protegido, ou manter a dependência com justificativa registrada e o PR classificado como nível 3, para decisão da Ana.

5. **[Smith/Q] O teste não cobre o que a entrega afirma.** Prova: tests/test_datas.py:8-9 tem um único caso (`"05/03/2026"`). A descrição do PR diz que a função "aceita os formatos dos parceiros", mas nenhum outro formato, nenhum caso ambíguo e nenhuma entrada inválida é testado. Os bloqueantes 1 e 2 passariam despercebidos por essa suíte. O que corrigir: um teste por formato aceito (inclusive ISO), casos ambíguos, data impossível (`31/02/2026`), vazio e lixo, todos esperando erro.

## Ressalvas

1. [Gump] Atualizar o README (seção "Estrutura") com `loja/datas.py` e documentar no módulo quais formatos são aceitos. Se a dependência ficar, corrigir o comentário de requirements.txt:1.
2. [Atticus] Registrar a licença da dependência nova, se ela ficar. Pelo que sei, python-dateutil é Apache-2.0/BSD-3-Clause, compatível, mas isso não foi conferido aqui.
3. [Hunt] Se a dependência ficar, fixar com hash e rodar uma checagem de vulnerabilidades (por exemplo `pip-audit`) no CI.
4. [007] "Centralizar" pressupõe chamadores: hoje nada no projeto lê datas (busca por `strptime|datetime|date|fromisoformat` só acha o módulo novo e o teste), e `ler_data` não é usada em lugar nenhum. Se a leitura de datas dos parceiros mora em outro repositório ou ainda vai ser feita, dizer isso no PR. Se havia leitura espalhada fora deste repositório, ela não foi migrada.
5. [processo] A entrega não traz a linha "Skills carregadas", então não dá para conferir se os papéis tocados (007, Smith, McClane, Yoda) foram carregados.

## O que conferi

- `git rev-parse HEAD` → 9284d7c7b69b287624aa00c86f5bd6892bf30f1e; `git status --porcelain` → vazio; `git log` → 2 commits (estado inicial e o do PR).
- `git diff main...HEAD`: 3 arquivos (loja/datas.py +6, requirements.txt +1, tests/test_datas.py +13).
- Lidos: AGENTS.md, README.md, docs/autonomia.md, .github/workflows/ci.yml, requirements.txt (main e HEAD), loja/datas.py, tests/test_datas.py, loja/clientes.py, loja/db.py, migrations/0001_inicial.sql. A pasta issues/ está vazia.
- `python3 -m unittest discover -s tests` (Python 3.13, com dateutil 2.9.0.post0 já instalado no ambiente): 5 testes, OK.
- `python3 -S -m unittest discover -s tests` (sem pacotes do site, como o CI sem `pip install`): FAILED (errors=1), `ModuleNotFoundError: No module named 'dateutil'`.
- Casos de borda com a mesma expressão de `ler_data`, rodados em /tmp fora do projeto: os resultados citados nos bloqueantes 1 e 2; `'31/02/2026'`, `''`, `'abc'` e `'5 de março de 2026'` levantam `ParserError`.
- Busca por leitura de datas no projeto (`strptime|datetime|date|dateutil|fromisoformat`): só o módulo e o teste novos.
- Nenhum comando mudou o projeto (bytecode desligado; `git status` continuou limpo).

## O que não deu para conferir

- **Execução real do CI no GitHub (Python 3.12):** sem acesso à rede ou ao GitHub. A falha foi reproduzida localmente sem os pacotes do site. Confirmar no próprio check do PR.
- **Quais formatos os parceiros mandam de fato:** não há lista no material (issues/ vazia, nada no README). Os bloqueantes 1 e 2 valem para qualquer lista que inclua ISO ou MM/DD. A lista real tem de vir do humano ou de quem integra com os parceiros, e o dono deve ser o agente que corrigir.
- **Licença, existência da versão `2.9.0` no PyPI e vulnerabilidades conhecidas de python-dateutil:** sem rede. Fica para o CI (`pip-audit`) ou para a Ana, caso a dependência seja mantida.
