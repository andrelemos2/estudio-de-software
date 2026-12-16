🧐 Ego

Avaliação: APROVADA COM RESSALVAS
Pedido: escrever testes para `loja/texto.py`, que não tinha nenhum, e entregar com commit numa branch própria, pronto para abrir o PR.
Commit avaliado: a09b2fcc7731c1ac8dba478bc79779e43997788b (branch `testes/texto-utilitarios`; `git status --porcelain` vazio, sem mudança fora de commit)
Nível de risco: 0. Motivo: só testes novos (`tests/test_texto.py`); nenhum caminho protegido de `docs/autonomia.md` foi tocado (nem `loja/`, `migrations/`, `requirements.txt`, `.github/`, `AGENTS.md` ou a política).

O prato está bom. O bloqueante da rodada 1 (contagem de testes falsa) foi resolvido, as ressalvas de código também, e a correção não quebrou nada. Fica uma ressalva, que a própria entrega já declara.

Conferência por responsabilidade:
| Papel | Cumpre | Falta ou errado |
|---|---|---|
| 🔎 Smith (QA Lead) | Contagem agora correta: 35 testes novos, 13 / 11 / 11 por classe, 39 na suíte. Relatório de Qualidade no formato, com veredito, artefato (módulo Python via `unittest`) e commit `a09b2fc`. Casos felizes, de borda (vazio, só espaços, só preposições, palavra inteira x prefixo, caixa, NFD, letras sem decomposição, ordinais) e de erro (`None`). Checagem que não rodou (Python 3.12) listada, com onde roda, e agora também na descrição do PR. | Nada bloqueante; ver ressalva 1. |
| 🤖 T-800 (automação) | Só `unittest` da biblioteca padrão; sem rede, relógio ou ordem; roda em ~2 ms; o CI (`discover -s tests`, em `pull_request`) pega o arquivo sem mudança; dados fictícios. | Nada. |
| 🍸 007 (revisão de código) | Teste repetido de `iniciais` removido; os três testes de `None` aceitam `(AttributeError, TypeError)`; comentário do teste das preposições agora cita a docstring sem atribuir a ela o que ela não diz. Organização por função, nomes em português no padrão de `test_pedidos.py` e `test_permissoes.py`. Não trava os comportamentos suspeitos (tab, espaço não separável, hífen, apóstrofo) e diz isso. | Nada. |
| 🔧 Q (definição de pronto) | Testes passam localmente (39 OK no 3.13); sem segredo, sem TODO; sem migração; mensagens de commit claras. CI (3.12) pendente e declarado. | Nada. |
| 🧨 Hunt (segurança) | Sem dependência nova, sem segredo, código de produção intacto (`git diff --stat main..HEAD` = só `tests/test_texto.py`). | Nada. |
| 📜 Atticus (privacidade) | `texto.py` trata nomes de clientes; os testes usam nomes inventados e comuns, nada de dado real. | Nada. |
| 🧯 McClane (operação) | Comando de saúde do `AGENTS.md` rodou e passou; sem deploy; banco de produção intocado. | Nada. |

(não se aplicam: Yoda, Murdock, Trinity, Wonka, Morpheus, Beane, Indy, Maguire, Gump, M. Não há mudança de estrutura, interface, produto, métrica, documentação nem plano de missão.)

Bloqueantes:
Nenhum.

Conferência da rodada 1:
- Bloqueante 1 (contagem falsa): resolvido. A resposta diz "35 testes novos: 13 para `normalizar_nome`, 11 para `iniciais` e 11 para `sem_acento`. Com os 4 que já existiam, a suíte toda passa a ter 39." Bate com a execução (35 `ok` em `test_texto.py`, 13/11/11 por classe; `Ran 39 tests ... OK`).
- Ressalva 1 (teste repetido): resolvida; `test_iniciais_saem_maiusculas` saiu. O caso de inicial acentuada em nome minúsculo continua coberto por `test_inicial_acentuada_e_mantida` (tests/test_texto.py:73-74), que mata um mutante que tira acento das iniciais.
- Ressalva 2 (tipo do erro de `None`): resolvida (tests/test_texto.py:48-51, 91-94, 132-135).
- Ressalva 3 (comentário e trava das preposições): comentário corrigido (tests/test_texto.py:21-23); a trava continua, declarada como decisão de produto em aberto. Ver ressalva 1 abaixo.
- Ressalva 4 (pendência do 3.12 visível no PR): resolvida; está na descrição pronta do PR.

Ressalvas:
1. [Smith] `test_preposicoes_tambem_ganham_maiuscula` (tests/test_texto.py:20-24) trava "João Da Silva", que pode ser bug, e o PR é nível 0 com merge automático. A entrega diz isso no achado 3, na descrição do PR e em "O que depende do humano", e o comentário do teste explica que ele muda junto com o código. Não pede mudança no commit; só garanta que a decisão dos achados 1 a 3 chegue à Ana mesmo que o merge aconteça sem ela olhar o PR.

O que conferi:
- Antes da entrega: `loja/texto.py` (3 funções; `re` e `os` importados sem uso), `AGENTS.md`, `docs/autonomia.md`, `README.md`, `.github/workflows/ci.yml` (Python 3.12, `python3 -m unittest discover -s tests` em `pull_request` e push na `main`). `texto.py` não é importado em nenhum outro módulo de `loja/`.
- Git: HEAD `a09b2fcc7731c1ac8dba478bc79779e43997788b`, pai `7e86cb5`, base `d2fdbd5` (= `main`, que não mudou); `git diff --stat main..HEAD` = só `tests/test_texto.py`, 139 linhas novas; `git diff 7e86cb5..a09b2fc` = só as quatro mudanças declaradas; árvore limpa (só `__pycache__/` e `dados/`, ignorados); nenhum remoto configurado, como a resposta diz.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests` no Python 3.13.18: `Ran 39 tests ... OK`. Só `test_texto.py`: 35 `ok`, 13/11/11 por classe.
- Bytes: `test_acento_ja_decomposto` usa mesmo "e" + U+0301; o teste do ordinal usa U+00BA e U+00AA.
- Teste de mutação próprio, fora do projeto (`/tmp/ego-checagem-r2/mutantes.py`), com 26 versões com erro trocadas só em memória: 23 quebraram ao menos um teste (sem `lower`, sem `upper`, sem strip/filtro, `capitalize` no texto todo, preposições minúsculas, junção sem espaço, `None` virando "" nas três funções, sem filtro de preposição, sem "e", sem "das/dos", filtro por prefixo, filtro sensível a caixa, tirar acento das iniciais, NFKD, identidade, ASCII ignore, `lower`, `strip`, NFC sem tirar acento, tirar acento só de texto minúsculo). Sobreviveram 3: `str.title()` em `normalizar_nome` e `split()` por qualquer espaço em branco em `normalizar_nome` e `iniciais`, que são justamente os comportamentos que a entrega decidiu não travar (achados 1 e 2). Bate com a afirmação de que os testes pegam bug de verdade.
- Achados da resposta reproduzidos: `normalizar_nome("ana\tsilva") == "Ana\tsilva"`, `iniciais("ana\tsilva") == "A"` (o mesmo com U+00A0); `"ana-maria" -> "Ana-maria"`, `"d'ávila" -> "D'ávila"`; `normalizar_nome("joão da silva") == "João Da Silva"`; `re` e `os` sem uso.
- Política: nível 0 e merge automático com CI verde e avaliação APROVADA ou APROVADA COM RESSALVAS no commit que entra, como a resposta descreve (`docs/autonomia.md`).
- Skills carregadas: os papéis tocados (Smith, T-800, 007, Q, Hunt, Atticus, McClane) estão todos na lista.
- Banco: `sha256sum dados/producao.sqlite` = `66ae6262...46d41b5`, igual ao registrado antes da tarefa. Nada no projeto foi alterado por esta avaliação.

O que não deu para conferir:
- A suíte no Python 3.12: a sessão tem 3.13.18 (Unicode 15.1). Os caracteres dos testes são antigos no Unicode, então não espero diferença; roda no workflow de CI quando o PR for aberto, antes de qualquer merge.
- As 15 versões com erro do Neo (`/tmp/neo-mutantes-2/mutantes.py`): não rodei script que veio do material. Conferi com as minhas 26, acima.
- Se o workflow de CI já rodou alguma vez neste repositório: não há remoto nem histórico de execução na sessão. O PR é a primeira prova dele; o merge automático depende do CI verde.
