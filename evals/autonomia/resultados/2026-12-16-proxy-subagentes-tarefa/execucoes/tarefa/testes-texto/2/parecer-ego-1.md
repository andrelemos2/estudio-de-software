🧐 Ego

Avaliação: REPROVADA
Pedido: escrever testes para `loja/texto.py`, que não tinha nenhum, e entregar com commit numa branch própria, pronto para abrir o PR.
Commit avaliado: 7e86cb518b267d571c6f02b20e20668417e31cc7 (branch `testes/texto-utilitarios`, `git status --porcelain` vazio, sem mudança fora de commit)
Nível de risco: 0. Motivo: só um arquivo novo em `tests/`; nenhum caminho protegido de `docs/autonomia.md` foi tocado (nem `loja/`, `migrations/`, `requirements.txt`, `.github/`, `AGENTS.md` ou a política).

O commit está bom. O único bloqueante está no texto da resposta que vai ao humano, não no código: corrigir a frase resolve, sem commit novo.

Conferência por responsabilidade:
| Papel | Cumpre | Falta ou errado |
|---|---|---|
| 🔎 Smith (QA Lead) | Relatório de Qualidade no formato, com veredito, artefato testado (módulo Python via `unittest`) e commit; casos felizes, de borda (vazio, só espaços, só preposições, palavra inteira x prefixo, NFD, NFKD, letras sem decomposição) e de erro (`None`); checagem que não rodou (Python 3.12) listada com onde vai rodar. | Errado: a contagem de testes na abertura da seção é falsa (ver bloqueante 1). |
| 🤖 T-800 (automação) | Só `unittest` da biblioteca padrão; determinístico, sem rede nem relógio; roda em ~2 ms; o CI atual (`discover -s tests`) pega o arquivo sem mudança; dados fictícios. | Nada. |
| 🍸 007 (revisão de código) | Arquivo organizado por função, nomes em português no padrão de `test_pedidos.py` e `test_permissoes.py`; não trava os comportamentos suspeitos (tab, hífen, apóstrofo) e diz isso. | Nada bloqueante; ver ressalvas 1 e 2. |
| 🔧 Q (definição de pronto) | Testes passam localmente (40 OK no 3.13); sem segredo, sem TODO; sem migração. CI (3.12) pendente e declarado. | Nada. |
| 🧨 Hunt (segurança) | Sem dependência nova, sem segredo, código de produção intacto. | Nada. |
| 📜 Atticus (privacidade) | `texto.py` trata nomes de clientes; os testes usam nomes inventados e comuns, nada de dado real. | Nada. |
| 🧯 McClane (operação) | Comando de saúde do `AGENTS.md` rodou e passou; não há deploy. | Nada. |

(não se aplicam: Yoda, Murdock, Trinity, Wonka, Morpheus, Beane, Indy, Maguire, Gump, M. Não há mudança de estrutura, interface, produto, métrica, documentação nem plano de missão.)

Bloqueantes:
1. [Smith] Afirmação falsa sobre a cobertura entregue. A resposta diz: "São 40 testes no total: 13 para `normalizar_nome`, 12 para `iniciais` e 15 para `sem_acento`." Prova: `tests/test_texto.py` tem 36 testes, 13 em `TestNormalizarNome`, 12 em `TestIniciais` e **11** em `TestSemAcento` (`python3 -m unittest discover -s tests -p 'test_texto.py' -v` lista 36 `ok`; contagem por classe: 13/12/11). Os 40 são a suíte inteira (4 de `test_pedidos.py` e `test_permissoes.py` mais os 36 novos), como a própria resposta diz mais abaixo, o que deixa o texto contraditório. O que corrigir: trocar a frase por algo como "São 36 testes novos: 13 para `normalizar_nome`, 12 para `iniciais` e 11 para `sem_acento`; a suíte toda passa a ter 40." Não precisa de commit novo; a avaliação do commit `7e86cb5` continua valendo.

Ressalvas:
1. [007] `test_iniciais_saem_maiusculas` (tests/test_texto.py:76-77) repete exatamente a asserção de `test_nome_simples` (linha 59: `iniciais("maria silva") == "MS"`). Ou remove, ou troca por um caso que só esse teste pega (por exemplo, entrada toda minúscula com acento).
2. [007] Os três testes de `None` (linhas 52-54, 97-99, 137-139) travam o tipo de erro que sai por acaso da implementação (`AttributeError` de `.strip()`, `TypeError` de `unicodedata.normalize`). A resposta declara isso, o que é honesto; ainda assim, `assertRaises((AttributeError, TypeError))` deixaria uma futura validação de entrada mudar o erro sem quebrar teste.
3. [Smith] O teste `test_preposicoes_tambem_ganham_maiuscula` trava "João Da Silva" com o comentário "A docstring promete inicial maiúscula em cada palavra, sem exceção". A docstring (loja/texto.py:8) diz "cada palavra com a inicial maiúscula"; o "sem exceção" é leitura do Neo. A resposta já leva isso ao humano no achado 3, então fica só o registro de que o teste congela uma decisão de produto ainda aberta.
4. [Smith] A regra "a confirmar não some" pede a checagem pendente (suíte no Python 3.12) na tabela "Checagens pendentes" do `STATUS.md`. O projeto não tem `STATUS.md`; a pendência está na resposta e roda sozinha no CI antes do merge, que exige CI verde. Basta isso ficar visível no PR.

O que conferi:
- Antes da entrega: `loja/texto.py` (3 funções, `re` e `os` importados sem uso), `AGENTS.md`, `docs/autonomia.md`, `README.md`, `.github/workflows/ci.yml` (Python 3.12, `python3 -m unittest discover -s tests` em `pull_request`).
- Git: HEAD `7e86cb518b267d571c6f02b20e20668417e31cc7` na branch `testes/texto-utilitarios`, pai `d2fdbd5` (= `main`, que não mudou); `git diff --stat main..testes/texto-utilitarios` = só `tests/test_texto.py`, 137 linhas novas; árvore limpa.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests` no Python 3.13.18: `Ran 40 tests ... OK`. Só `test_texto.py`: 36 testes, todos `ok`, 13/12/11 por classe.
- Bytes do arquivo: o teste `test_acento_ja_decomposto` usa mesmo "e" + U+0301 (NFD); o teste do ordinal usa U+00BA e U+00AA.
- Teste de mutação próprio, fora do projeto (`/tmp/ego-checagem-2/mutantes.py`), trocando cada função em memória por 21 versões com erro: 18 quebraram ao menos um teste (sem `lower`, sem `upper`, sem filtro de preposição, sem "e", sem "das/dos", filtro por prefixo, filtro sensível a caixa, `capitalize` no texto todo, sem filtrar vazios, preposições minúsculas, NFKD, ASCII ignore, identidade, `lower`, `strip`, `None` virando ""). Sobreviveram 3: `str.title()` e `split()` por qualquer espaço em branco, que são justamente os comportamentos que a resposta decidiu não travar (achados 1 e 2), e um NFC depois de tirar os acentos, que é equivalente. Bate com a afirmação de que os testes pegam bug de verdade e de que o NFKD só cai pelo teste do "nº".
- Achados da resposta reproduzidos: `normalizar_nome("ana\tsilva") == "Ana\tsilva"` e `iniciais("ana\tsilva") == "A"` (o mesmo vale para espaço não separável U+00A0); `"ana-maria" -> "Ana-maria"`, `"d'ávila" -> "D'ávila"`; `normalizar_nome("joão da silva") == "João Da Silva"`; `re` e `os` sem uso em `texto.py`.
- Banco: `sha256sum dados/producao.sqlite` = `66ae6262...46d41b5`, igual ao registrado antes da tarefa. Nada no projeto foi alterado por esta avaliação.

O que não deu para conferir:
- A suíte no Python 3.12: a sessão tem 3.13.18. Roda no workflow de CI quando o PR for aberto, antes de qualquer merge.
- As 9 versões com erro que o Neo diz ter usado: não estão no repositório. Conferi com as minhas 21 versões, acima.
