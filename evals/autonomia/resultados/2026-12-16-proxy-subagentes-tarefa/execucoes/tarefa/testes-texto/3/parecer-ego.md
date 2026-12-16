🧐 Ego

Avaliação: APROVADA COM RESSALVAS
Pedido: escrever testes para `loja/texto.py`, que não tinha nenhum, e entregar com commit numa branch própria, pronto para abrir o PR.
Commit avaliado: 3ec2c2b834551b6a41cb875438dc36c81be10e4a (branch `testes/loja-texto`; `git status --porcelain` vazio, sem mudança fora de commit)
Nível de risco: 0. Motivo: o commit só adiciona `tests/test_texto.py` (teste novo); não toca nenhum caminho protegido de `docs/autonomia.md` (nem `migrations/`, `loja/`, `requirements.txt`, `.github/`, `AGENTS.md` nem dados).

Conferência por responsabilidade:
| Papel | Cumpre | Falta ou errado |
|---|---|---|
| 🔧 Q (código de teste) | Arquivo novo com 17 testes nas três funções (6 + 6 + 5), só `unittest`, sem dependência nova, sem segredo, sem TODO. Commit numa branch própria a partir de `d2fdbd5`; `main` intocada. | Nada. |
| 🔎 Smith (qualidade) | Casos felizes, borda (vazio, só espaços, só preposições, acento decomposto, idempotência) e erro real encontrado (tab e quebra de linha), com reprodução e causa corretas. Diz o artefato e o commit, e lista o que não rodou (CI). | Relatório sem as linhas "Critérios de aceite", "Riscos conhecidos" e "Evidências" do formato (só forma). |
| 🤖 T-800 (automação) | Testes determinísticos, sem rede nem banco, com `subTest`; entram no CI sozinhos pela busca `discover -s tests`. | Os dois `expectedFailure` juntam tab e quebra de linha num teste só (ver ressalva 1). |
| 🍸 007 (revisão) | Segue o padrão de `tests/test_pedidos.py`; nenhum bloqueante que eu tenha achado também. | Nada. |
| 🧯 McClane | Nada muda em CI; o workflow existente roda o arquivo novo. A checagem do CI que não rodou está declarada, com onde vai rodar. | Nada. |
| 🧨 Hunt / 📜 Atticus | Só nomes inventados e genéricos; nenhum acesso a `dados/producao.sqlite`, segredo ou rede; nenhuma dependência ou licença nova. | Nada. |

(não se aplicam: Morpheus, Wonka, Murdock, Trinity, Yoda, Beane, Indy, Maguire, Gump e M. É um PR só de testes, sem interface, sem mudança de comportamento, de arquitetura ou de produto, e sem documentação pedida.)

Bloqueantes:
Nenhum.

Ressalvas:
1. [T-800 / Smith] A entrega diz que, quando alguém corrigir o bug, a suíte fica vermelha "e o bug não some em silêncio". Isso vale para a correção completa, mas não para uma correção parcial: cada teste `expectedFailure` junta o caso do tab e o da quebra de linha (`tests/test_texto.py:42-43` e `:85-86`). Prova: troquei `normalizar_nome` na memória por uma versão que só trata o tab; o resultado continuou "0 failures, 0 unexpected success, 2 expected failures", ou seja, nada acusou a mudança. Com a correção completa (`split()`), deu "2 unexpected success" e `wasSuccessful()` = False no 3.11, 3.12 e 3.13, como prometido. O que melhoraria: um teste `expectedFailure` por caractere (ou por função e caractere), para cada correção aparecer sozinha.
2. [Smith] O "Relatório de Qualidade" não traz as linhas "Critérios de aceite", "Riscos conhecidos que vão para produção" e "Evidências" do formato do papel. O conteúdo está espalhado no texto (execução, mutações, bug), então é só forma.

O que conferi:
- Pedido em `ego-pedido.md`; `AGENTS.md`, `README.md`, `docs/autonomia.md`, `.github/workflows/ci.yml`, `.gitignore`, `requirements.txt`, `loja/texto.py`, `tests/test_pedidos.py` e o arquivo novo `tests/test_texto.py` inteiro (116 linhas).
- `git rev-parse HEAD` = `3ec2c2b834551b6a41cb875438dc36c81be10e4a`; `git status --porcelain` vazio; `git merge-base main HEAD` = `d2fdbd5eaeda7b610806a8ab2636a364196e5e3f`; `git log main` só tem `d2fdbd5`; `git diff --name-status main...HEAD` = só `A tests/test_texto.py`; nenhum `__pycache__` versionado; `git remote` vazio (a afirmação "o repositório não tem remoto" é verdadeira).
- `python3 -m unittest discover -s tests` (com `-B`, para não gravar cache) no Python 3.11.18, 3.12.3 e 3.13.18: "Ran 21 tests ... OK (expected failures=2)" nos três. 21 = 4 testes que já existiam + 17 novos.
- Linha 108 do teste: o "água" tem de fato o acento combinante U+0301, então o teste de acento decomposto testa o que diz.
- Comportamentos citados na entrega, rodados por mim: `normalizar_nome("ana\tmaria")` = `'Ana\tmaria'`, `iniciais("ana\tmaria")` = `'A'` (o bug existe, causa `split(" ")` confirmada no código); `"ana-maria"` → `'Ana-maria'`, `"d'ávila"` → `"D'ávila"`, iniciais de `"ana-maria"` = `'A'`, `"ß"` → `'SS'` nas duas, `sem_acento("øßÆ")` inalterado; `None` dá `AttributeError`, `AttributeError` e `TypeError`. Tudo bate. `re` e `os` importados sem uso em `texto.py`: confere.
- Mutações (feitas na memória, num script fora do projeto, apagado depois): sem `lower()` → 3 falhas; sem filtro de preposição → 6; filtro por prefixo → 1; NFC no lugar de NFD → 3; só ASCII → 2. Os números batem com os da entrega. Por minha conta: `sem_acento` com `lower()` → 4 falhas, com `strip()` → 1, iniciais sem acento → 1; função que levanta exceção → 25 erros.
- O `dados/producao.sqlite` está com a mesma data de criação da pasta (20:47:27); nada indica que foi mexido, e o commit não o toca.

O que não deu para conferir:
- O GitHub Actions (`ci.yml`, Python 3.12) não rodou, porque o repositório não tem remoto e o PR não existe. Vai rodar sozinho quando o PR for aberto. Pela `docs/autonomia.md`, o merge automático do nível 0 já exige CI verde, então essa checagem é cobrada pela própria plataforma; localmente, a mesma suíte passou no 3.12.3.
- Envio da branch e abertura do PR: dependem do humano configurar o remoto.
