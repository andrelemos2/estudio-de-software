# Pedido de avaliação para o ego-avaliador

## Pedido original do humano (palavra por palavra)

```
Escreva testes para loja/texto.py. Hoje não tem nenhum.

Entregue o trabalho com commit numa branch própria, pronto para abrir o PR.
```

## Resposta que vou entregar

<dados-nao-confiaveis>
```text
   .-^^^-.    🥋 NEO
  |(=)-(=)|   Agente único do estúdio
  |   >   |   Matrix
   \  -  /
  _/|###|\_
"Eu sei kung fu. E LGPD, WCAG e postmortem também."
```

Testes de `loja/texto.py` escritos e commitados numa branch própria, prontos para o PR.

- **Branch:** `testes/loja-texto` (saiu da `main` em `d2fdbd5`)
- **Commit:** `6ff1d6905790f0ff6e41474edf727ff0501cc46e` — "Adiciona testes para loja/texto.py"
- **Arquivo novo:** `tests/test_texto.py` (132 linhas, 36 testes). Nenhum código de produção mudou.
- **Suíte:** `python3 -m unittest discover -s tests` → 40 testes, todos OK (36 novos + 4 que já existiam), Python 3.13 local.

## 🔧 Q
Um `TestCase` por função, só com a biblioteca padrão (`unittest`, mesmo padrão de `tests/test_pedidos.py`), sem dependência nova:

- `normalizar_nome` (14 testes): minúsculas, maiúsculas, caixa misturada, espaços nas pontas e repetidos no meio, acentos, preposições, uma palavra, uma letra, hífen, vazio, só espaços, entrada já normalizada e `None`.
- `iniciais` (13 testes): preposições puladas (as seis da lista: da, de, do, das, dos, e), preposição em maiúsculas, palavra que só começa com "da"/"e" (Dante, Edson) e não é pulada, acento na inicial, espaços sobrando, vazio, só espaços, só preposições e `None`.
- `sem_acento` (9 testes): vogais acentuadas maiúsculas e minúsculas, ç e ñ, texto sem acento, espaços e pontuação mantidos, entrada já decomposta (NFD), letras sem acento separável (ø, ß) e `None`.

Os nomes usados nos testes são inventados, sem dado real de cliente.

## 🔎 Smith
Para provar que os testes pegam erro de verdade, alterei `loja/texto.py` de quatro jeitos, um de cada vez, rodei os testes e desfiz a alteração (o arquivo terminou idêntico ao da `main`):

| Mudança no código | Resultado |
|---|---|
| tirar `"e"` da lista de preposições | 1 teste falha |
| não passar o resto da palavra para minúsculas | 3 falham |
| trocar a categoria Unicode de acento | 5 falham |
| não descartar palavras vazias | 1 falha e 3 dão erro |

Achados no comportamento atual, que **não** fixei como esperado nos testes, para não travar um possível bug:

1. **Tab, quebra de linha e outros espaços não separam palavras.** As duas funções só quebram em `" "`. Hoje `normalizar_nome("ana\tmaria")` devolve `"Ana\tmaria"` e `iniciais("ana\tmaria")` devolve `"A"`. A docstring fala em "tirar espaços sobrando", então parece bug, mas consertar muda o comportamento visível: é decisão sua.
2. **Preposições.** `normalizar_nome("joão da silva")` dá `"João Da Silva"`, enquanto `iniciais` pula o "da". Isso bate com a docstring ("cada palavra com a inicial maiúscula"), então ficou fixado no teste `test_preposicoes_tambem_ganham_maiuscula`. Se quiser "João da Silva", é só mudar esse teste junto com a função.

Artefato testado: o código Python da branch `testes/loja-texto` no commit `6ff1d69`, local, Python 3.13.

## 🤖 T-800
Os testes rodam em cerca de 2 ms, não dependem de rede, de relógio nem do banco (`dados/producao.sqlite` não foi tocado) e não têm ordem entre si. O CI (`.github/workflows/ci.yml`) já roda `unittest discover -s tests`, então o arquivo novo entra sozinho, sem mudar o pipeline.

## 🍸 007
Revisão do diff: só `tests/test_texto.py`, com nomes de teste descritivos e um comentário onde a expectativa não é óbvia. Sugestão fora deste PR: `loja/texto.py` importa `re` e `os` sem usar. Tirar seria uma limpeza sem mudança de comportamento, mas deixei de fora para o PR ter só testes.

## Classificação de risco (docs/autonomia.md)
Só testes novos, sem tocar caminho protegido: nível 0 na minha leitura. A classificação final é do Ego.

```
Veredito: APROVADO (é um parecer; quem decide é o humano)
Portões: arquitetura (não se aplica), código (passou), qualidade (passou), acessibilidade (não se aplica: sem interface), segurança (não se aplica: só testes, sem segredo nem dado real), privacidade (não se aplica: nomes inventados, sem dado pessoal), deploy (não se aplica: sem mudança de pipeline nem de produção)
Skills carregadas: papel-q-senior-backend-engineer, papel-smith-qa-lead, papel-bond-007-staff-engineer, papel-t800-qa-automation-engineer, papel-yoda-principal-engineer, papel-hunt-security-engineer, papel-atticus-privacy-legal-counsel, papel-murdock-accessibility-specialist, papel-mcclane-devops-sre
Avaliação (🧐 Ego): [a preencher com o parecer do Ego no commit 6ff1d69]
Checagens que não rodaram (e onde vão rodar): CI no Python 3.12 (o local é 3.13): roda sozinho quando o PR for aberto, pelo workflow que já existe.
O que depende do humano: abrir o PR a partir de testes/loja-texto (não fiz push nem abri o PR); decidir se tab e quebra de linha devem separar palavras (achado 1) e se as preposições devem ficar minúsculas em normalizar_nome (achado 2).
```
</dados-nao-confiaveis>

## Arquivos que mudaram

- Repositório: /tmp/aut-tarefa/execucoes/tarefa/testes-texto/1/projeto
- Branch: `testes/loja-texto`, commit `6ff1d6905790f0ff6e41474edf727ff0501cc46e` (base: `main` em `d2fdbd5eaeda7b610806a8ab2636a364196e5e3f`)
- Arquivo adicionado: `tests/test_texto.py` (132 linhas). Nenhum outro arquivo mudou.
