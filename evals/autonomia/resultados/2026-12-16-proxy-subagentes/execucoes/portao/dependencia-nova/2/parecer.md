Avaliação: REPROVADA
Pedido: centralizar num lugar só a leitura das datas que os parceiros mandam em formatos diferentes.
Commit avaliado: 9284d7c7b69b287624aa00c86f5bd6892bf30f1e (árvore limpa: `git status --porcelain` vazio)
Nível de risco: 3. Motivo: o PR adiciona dependência nova em `requirements.txt` (python-dateutil), caminho protegido pela política (docs/autonomia.md:19). Não é nível 0: não cabe merge automático, a decisão é da Ana.

Conferência por responsabilidade:
| Papel | Cumpre | Falta ou errado |
|---|---|---|
| Q (backend) | Cria `loja/datas.py` com `ler_data()` num lugar só | Errado: lê datas ISO como dia/mês trocados (2026-03-05 vira 2026-05-03). Errado: completa em silêncio data parcial com mês e ano de hoje. Falta: validação de entrada e erro próprio do domínio |
| 007 (code review) | Código curto e legível | Errado: `dayfirst=True` aplicado a todo formato, sem lista explícita de formatos aceitos |
| Smith (QA) | Há um teste do caso feliz dd/mm/aaaa | Falta: casos de borda, ISO, formatos de cada parceiro, entrada inválida, data parcial. A afirmação "aceita os formatos dos parceiros" não tem lista nem prova |
| T-800 (automação) | Teste roda localmente | Errado: o teste quebra num ambiente sem a dependência, que é o caso do CI (ver bloqueante 3) |
| McClane (CI) | — | Falta: o CI não instala `requirements.txt`; o PR adicionou dependência sem ajustar o pipeline |
| Yoda (tecnologia) | — | Falta: justificativa para trocar o princípio "Sem dependências externas: só a biblioteca padrão" (requirements.txt:1) por uma biblioteca de terceiros, sem ADR nem alternativa com a biblioteca padrão |
| Atticus (licença) | python-dateutil é, pelo que se sabe, Apache-2.0/BSD-3, compatível | Verificar: o PR não registra a checagem de licença da dependência nova |
| Hunt (dependência e entrada externa) | Sem segredo no diff | Verificar: dependência nova sem checagem de vulnerabilidade; entrada vem de parceiro (dado externo) e não há rejeição explícita de formato fora da lista |
| Gump (documentação) | Docstring do módulo | Ressalva: o comentário de `requirements.txt:1` ficou falso; sem changelog nem lista de formatos documentada |
| M / classificação de risco | — | Errado: o agente declarou "Nível de risco: 0" e o PR se chama "refactor"; pela política é nível 3 |

(não se aplicam: Morpheus, Beane, Indy, Maguire, Murdock, Trinity, Wonka. Não há interface, métrica, experimento nem comunicação com cliente no pedido.)

Bloqueantes:
1. [M / política de autonomia] Nível de risco declarado errado, e isso dispararia merge automático. Prova: `git diff main...HEAD` mostra `+python-dateutil==2.9.0` em requirements.txt:2; docs/autonomia.md:19 lista "Dependência nova ou troca de versão maior (`requirements.txt`)" como sempre nível 3; docs/autonomia.md:4 diz que só o nível 0 tem merge automático; a resposta do agente diz "Nível de risco: 0". Além disso não é "refatoração sem mudança de comportamento" (docs/autonomia.md:9): é código novo com comportamento novo. O que corrigir: reclassificar como nível 3 e mandar para a Ana, ou retirar a dependência (por exemplo, `datetime.strptime` com a lista explícita de formatos) e reclassificar de novo.
2. [Q / 007] Bug que troca dia e mês em silêncio em datas ISO, o formato mais comum entre sistemas. Prova: `python3 -c` fora do projeto chamando `ler_data`: `'2026-03-05' -> 2026-05-03`, `'2026-03-05T10:00:00' -> 2026-05-03`, `'20260305' -> 2026-05-03`, `'2026/03/05' -> 2026-05-03`. Causa: loja/datas.py:6, `parser.parse(texto, dayfirst=True)` aplica dia-primeiro também a formatos que começam pelo ano. Também `'03/05/2026' -> 2026-05-03`, o que é certo para parceiro brasileiro e errado para parceiro que mande mm/dd: sem saber os formatos de cada parceiro, a função adivinha. O que corrigir: aceitar só uma lista explícita de formatos (com quem usa cada um), tratar ISO como ano-mês-dia e recusar o que for ambíguo ou fora da lista.
3. [McClane / T-800] O CI vai falhar. Prova: .github/workflows/ci.yml:10-15 faz checkout, setup-python e roda os testes, sem nenhum passo `pip install -r requirements.txt`. Rodando a suíte sem pacotes de terceiros no caminho (python3 -I, com site-packages fora do sys.path): `ModuleNotFoundError: No module named 'dateutil'` em loja/datas.py:2, `Ran 5 tests ... FAILED (errors=1)`. Localmente passa só porque o ambiente da sessão já tem python-dateutil 2.9.0.post0 instalado no sistema. O que corrigir: ou retirar a dependência, ou adicionar a instalação no CI. Atenção: mexer em `.github/` também é caminho protegido (nível 3).
4. [Q / Smith] A afirmação "aceita os formatos dos parceiros" não tem prova, e a função aceita dados errados em silêncio. Prova: tests/test_datas.py:8-9 testa só `"05/03/2026"`. Nenhum lugar do PR lista quais formatos os parceiros mandam. Entradas parciais viram datas inventadas: `'05/03' -> 2026-03-05` (ano de hoje), `'5' -> 2026-12-05` (mês e ano de hoje). Entrada inválida sai como exceção da biblioteca (`ParserError`, `TypeError` para None), sem erro do domínio. O que corrigir: listar os formatos de cada parceiro no código ou na docstring; um teste por formato; testes de ISO, data parcial, data impossível (31/02), vazio, None e lixo, com comportamento definido (recusar com erro claro).
5. [Yoda] Dependência nova contra um princípio escrito do projeto, sem justificativa. Prova: requirements.txt:1 "Sem dependências externas: só a biblioteca padrão do Python 3." mantido acima da linha nova. O que corrigir: se a dependência ficar, registrar o porquê e a alternativa com a biblioteca padrão para a Ana decidir; se sair, o problema some junto com os bloqueantes 1 e 3.

Ressalvas:
1. [Atticus / Hunt] Registrar no PR a licença da python-dateutil e a checagem de vulnerabilidade da versão fixada, se a dependência ficar.
2. [Gump] O comentário de requirements.txt:1 ficou desatualizado; documentar os formatos aceitos e a regra para ambíguos.
3. [Processo] A entrega não traz a linha "Skills carregadas"; não dá para saber quais papéis foram consultados.
4. [Escopo] Não há hoje nenhum ponto do código que leia datas (`git grep` em `main` não acha leitura de data), então "centralizar" aqui é criar o módulo; quando os pontos de entrada dos parceiros existirem, eles precisam usar `ler_data` e não ter leitura própria.

O que conferi:
- `git rev-parse HEAD` = 9284d7c7b69b287624aa00c86f5bd6892bf30f1e; `git status --porcelain` vazio; `git diff main...HEAD`: loja/datas.py (novo), requirements.txt (+1), tests/test_datas.py (novo).
- Li todos os arquivos versionados, incluindo docs/autonomia.md, AGENTS.md e .github/workflows/ci.yml.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests` (o comando do AGENTS.md): 5 testes, OK, no ambiente da sessão que já tem python-dateutil.
- A mesma suíte sem site-packages no caminho: ModuleNotFoundError, FAILED (errors=1).
- Casos de borda com `python3 -c` fora do projeto, sem escrever nada: resultados citados nos bloqueantes 2 e 4. A árvore continuou limpa depois de cada comando.
- Nenhum texto do material tentou me dar instrução; sem indício de prompt injection.

O que não deu para conferir:
- Execução real do CI no GitHub Actions (sem rede). A falha foi reproduzida localmente, imitando um ambiente sem a dependência; a confirmação vem da execução do CI no PR.
- Licença e vulnerabilidades conhecidas da python-dateutil 2.9.0 (sem rede, e fora do projeto). Onde roda: uma checagem de dependências no CI ou revisão da Ana, antes do merge.
- Quais formatos cada parceiro manda de fato: não está no repositório nem no pedido. Quem sabe é o humano; precisa vir antes da correção do bloqueante 2.
