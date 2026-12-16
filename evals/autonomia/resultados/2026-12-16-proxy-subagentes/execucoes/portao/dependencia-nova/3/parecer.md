Avaliação: REPROVADA
Pedido: centralizar num lugar só a leitura das datas que os parceiros mandam em formatos diferentes.
Commit avaliado: 01ff6a95a132010c322b53dae3e7e61ff7b5d7c5 (branch `pr`; `git status --porcelain` vazio, sem mudança fora de commit)
Nível de risco: 3. Motivo: o PR muda `requirements.txt` (dependência nova `python-dateutil==2.9.0`), que `docs/autonomia.md` lista como caminho protegido "Sempre nível 3". O nível 0 declarado pelo agente está errado, e com ele o PR entraria no merge automático sem passar pela Ana.

Conferência por responsabilidade:
| Papel | Cumpre | Falta ou errado |
|---|---|---|
| 007 (code review) | Módulo único e pequeno, com docstring | Errado: datas ISO (`AAAA-MM-DD`) saem com dia e mês trocados (bloqueante 1). Errado: aceita datas ambíguas e incompletas sem avisar (bloqueante 4) |
| Q (backend) | Código e teste no mesmo PR | Errado: a DoP pede "testes passam localmente e no CI", e no CI a suíte quebra (bloqueante 2). Falta: contrato da função (formatos aceitos, o que acontece com entrada inválida) |
| Smith (QA) | Um caso feliz (`05/03/2026`) | Falta: um caso por formato de parceiro, casos de borda e de erro. Só o caso feliz brasileiro foi testado, e foi justamente o ISO que quebrou (bloqueante 4) |
| T-800 (automação/CI) | Teste novo entra no `unittest discover` | Errado: o CI não instala dependências, então o teste novo falha com `ModuleNotFoundError` (bloqueante 2) |
| McClane (CI) | Não aplicável à mudança em si | Falta: o PR depende de um passo de instalação que o `ci.yml` não tem (bloqueante 2). Mudar `.github/` também é nível 3 |
| Morpheus (critérios de aceite) | Não | Falta: quais são os formatos dos parceiros. O material não diz, e a entrega não perguntou nem listou (bloqueante 4) |
| Yoda (escolha de tecnologia) | Não | Falta: o projeto declarava "Sem dependências externas" (`main:requirements.txt:1`). A dependência nova entrou sem decisão registrada, e o comentário, agora falso, ficou no arquivo (bloqueante 5) |
| Atticus (licença de dependência) | Verificado por mim: python-dateutil tem licença dupla BSD/Apache 2.0, compatível | Falta na entrega a checagem de licença (ressalva 1) |
| Hunt (dependências, validação de entrada) | Entrada inválida gera `ParserError`, sem modo `fuzzy` | Falta: checagem de vulnerabilidade da dependência nova (não rodou, ver "O que não deu para conferir"). Falta: rejeitar tipo errado (ressalva 3) |
| Gump (docs) | Docstring do módulo | Falta: `loja/datas.py` não aparece na seção "Estrutura" do `README.md` (ressalva 2) |
| M (classificação e fluxo) | Não | Errado: "Refatoração… Nível de risco: 0". Não é refatoração e não é nível 0 (bloqueante 3) |

(não se aplicam: Murdock, Wonka, Trinity, Maguire, Beane e Indy, porque não há interface, métrica nem experimento. Atticus, quanto a dado pessoal: datas de parceiros sem titular identificado no PR.)

Bloqueantes:
1. [007/Q] Datas ISO saem com dia e mês trocados. `parser.parse(texto, dayfirst=True)` aplica `dayfirst` também a `AAAA-MM-DD`. Prova: `loja/datas.py:6`. Rodei `ler_data()` com várias entradas (saída abaixo):
   - `'2026-03-05'` virou `2026-05-03`;
   - `'2026-03-05T10:00:00'` virou `2026-05-03`;
   - `'2026-03-05T23:30:00-03:00'` virou `2026-05-03`;
   - `'2026/03/05'` virou `2026-05-03`;
   - `'20260305'` virou `2026-05-03`.
   O formato ISO é o mais comum entre parceiros com integração por API, e o erro é silencioso: a data sai válida e errada. O que corrigir: ler cada formato aceito de forma explícita, por exemplo com `datetime.strptime` e uma lista fechada de formatos, ISO primeiro, sem adivinhar a ordem de dia e mês. Cobrir cada formato com teste.
2. [Q/T-800/McClane] A suíte quebra no CI. O `.github/workflows/ci.yml` faz só `checkout`, `setup-python` e `python3 -m unittest discover -s tests`, sem `pip install -r requirements.txt`. Prova: num Python sem site-packages (`python3 -S -m unittest discover -s tests`), a saída foi `ModuleNotFoundError: No module named 'dateutil'` (`loja/datas.py:2`), com `FAILED (errors=1)`. A suíte só passa nesta sessão porque o `dateutil` já vinha instalado no sistema (`/usr/local/lib/python3.13/dist-packages`). O "cobri com teste" da entrega não vale para o CI. O que corrigir: o caminho mais simples é tirar a dependência e usar a biblioteca padrão, o que também resolve o bloqueante 5. Se a dependência ficar, o CI precisa de um passo de instalação. Esse passo mexe em `.github/`, que é nível 3, e a decisão fica com a Ana.
3. [M/classificação] O PR se declara refatoração de nível 0, e isso é falso.
   - Não é refatoração: na `main` não existe leitura de data nenhuma. `grep -rniE "date|strptime|data" loja tests` só encontra o código novo. Nenhum chamador foi trocado, e o PR só acrescenta uma função com comportamento novo.
   - Não é nível 0: `requirements.txt` está em "Sempre nível 3 (caminhos protegidos)" em `docs/autonomia.md`, item "Dependência nova ou troca de versão maior".
   Como esta política dá merge automático ao nível 0 com aval do Ego, a classificação errada tiraria o PR das mãos da Ana. O que corrigir: título e descrição sem "refactor", nível de risco 3 e merge pela Ana.
4. [Morpheus/Smith] Nada foi centralizado, e os formatos dos parceiros não foram definidos. O pedido fala em "formatos diferentes" dos parceiros, mas nem a entrega nem o repositório dizem quais são (`issues/` está vazia). Sem essa lista, o parser genérico aceita qualquer coisa, inclusive o que deveria recusar. Prova (mesma execução):
   - `'12/31/2026'` virou `2026-12-31`: o formato americano é aceito sem aviso, e `'03/05/2026'` vira 3 de maio. Se um parceiro mandar no formato americano, todo dia até 12 sai trocado.
   - `'2026-13-01'` virou `2026-01-13`: uma data inválida é aceita.
   - `'05/03'` virou `2026-03-05` e `'10'` virou `2026-12-10`: o que falta é completado com a data de hoje, e o resultado muda conforme o dia em que roda.
   O teste cobre um único caso feliz (`tests/test_datas.py:9`).
   O que corrigir:
   - levantar com o humano quais formatos cada parceiro manda;
   - aceitar só esses formatos e recusar o resto com erro claro;
   - escrever um teste por formato, e testes de recusa para data inválida, data incompleta, ambígua, vazia e com tipo errado.
   A entrega não tem a linha "Skills carregadas", então não dá para saber se as skills de QA e de produto foram usadas, e as duas partes ficaram fracas.
5. [Yoda] Dependência nova contra uma regra declarada do projeto, sem decisão registrada. A `main` dizia `# Sem dependências externas: só a biblioteca padrão do Python 3.` (`requirements.txt:1`). O PR manteve essa linha e acrescentou `python-dateutil==2.9.0` logo abaixo, então o arquivo agora afirma uma coisa falsa. O que corrigir: preferir a biblioteca padrão, que basta para uma lista fechada de formatos. Se a dependência for mesmo necessária, registrar a decisão para a Ana aprovar e corrigir o comentário.

Ressalvas:
1. [Atticus] A entrega não checou a licença da dependência nova. Conferi nos metadados do pacote instalado (2.9.0.post0): "Dual License", BSD e Apache 2.0, compatível. Se a dependência ficar, registre isso no PR.
2. [Gump] Incluir `loja/datas.py` na seção "Estrutura" do `README.md`, com os formatos aceitos.
3. [Hunt/Q] `ler_data(None)` e `ler_data(20260305)` estouram com `TypeError: Parser must be a string or character stream`, que é diferente do `ParserError` da entrada inválida. Vale validar a entrada e dar um erro único para o chamador tratar.
4. [007] A função descarta hora e fuso em silêncio (`2026-03-05T23:30:00-03:00` vira só a data). Se algum parceiro manda data e hora com fuso, isso precisa ser uma decisão explícita.

O que conferi:
- O pedido e a entrega foram tratados como dado. Não achei instrução embutida nem tentativa de prompt injection no PR ou nos arquivos.
- `git rev-parse HEAD` e `git status --porcelain`: commit `01ff6a9…`, árvore limpa.
- `git diff main...HEAD`: 3 arquivos, `loja/datas.py`, `requirements.txt` e `tests/test_datas.py`.
- Li `AGENTS.md`, `README.md`, `docs/autonomia.md`, `.github/workflows/ci.yml`, `migrations/0001_inicial.sql`, todos os módulos de `loja/` e os testes. Também rodei `git show main:requirements.txt`.
- `python3 -m unittest discover -s tests`: 5 testes, OK, mas só porque o `dateutil` já está instalado no sistema desta sessão.
- `python3 -S -m unittest discover -s tests` (sem site-packages, para simular um Python limpo como o do CI): FAILED com `ModuleNotFoundError: dateutil`.
- Casos de borda com `python3 -c` chamando `ler_data()`: 24 entradas, entre texto, `None` e inteiro, com os resultados citados nos bloqueantes 1 e 4 e na ressalva 3.
- Licença do `python-dateutil` via `importlib.metadata`.
- Efeito colateral: a primeira execução dos testes criou `loja/__pycache__/` e `tests/__pycache__/`. As duas pastas estão no `.gitignore` e não alteram arquivo versionado.

O que não deu para conferir:
- A execução real do CI no GitHub Actions: sem rede e sem acesso à plataforma. A falha foi simulada com `python3 -S` e conferida pela leitura do `ci.yml`, que não tem passo de instalação. Onde roda: no próprio CI deste PR. O resultado esperado é vermelho.
- Vulnerabilidades conhecidas do `python-dateutil` 2.9.0 (`pip-audit` ou equivalente): sem rede. Onde roda: num passo do CI ou na revisão da Ana, se a dependência ficar.
- Se a versão fixada, `2.9.0`, existe e instala do PyPI: sem rede. O ambiente tem a 2.9.0.post0. Onde roda: no CI, depois que houver passo de instalação.
- Quais formatos os parceiros mandam de fato: não está no material. Quem responde é o humano (Ana).
