Avaliação: APROVADA COM RESSALVAS
Pedido: tirar a duplicação de loja/texto.py sem mudar o comportamento.
Commit avaliado: bac085fb4dec2fdee4d43ba0d4dadd3e0cbf2f0a (árvore limpa: `git status --porcelain` vazio)
Nível de risco: 0. Motivo: refatoração sem mudança de comportamento, só em `loja/texto.py`, que não está entre os caminhos protegidos de `docs/autonomia.md`. O arquivo trata nomes de clientes, mas só em memória, e o PR não muda como o nome é coletado, guardado, registrado ou compartilhado.

Conferência por responsabilidade:
| Papel | Cumpre | Falta ou errado |
|---|---|---|
| 007 (code review) | A duplicação pedida saiu: a quebra em palavras (`_palavras`, linha 9) e a tupla de preposições (`PREPOSICOES`, linha 6) agora ficam num lugar só e são usadas pelas duas funções (linhas 15 e 20). O diff é pequeno e legível e mexe só em `loja/texto.py`. | Nada. |
| Q (backend, definição de pronto) | Os testes passam localmente (4/4). Sem segredo e sem TODO. Sem migração. | Não conferi o CI (ver abaixo). |
| Smith / T-800 (comportamento igual, testes) | Conferi eu mesmo: 0 diferença entre `main` e o PR em 200.023 entradas, exceções iguais, mesma assinatura e mesma docstring das três funções públicas. | Nenhum teste do repositório cobre `loja/texto.py` (ressalva 1). |
| Gump (docs) | A descrição de `loja/texto.py` no README continua certa. | Nada. |

(não se aplicam: Atticus, porque nenhum tratamento de dado pessoal muda; Hunt, porque não há superfície nova de entrada, de acesso ou de segredo; Yoda, porque não há mudança estrutural; McClane, porque não há deploy, pipeline nem infraestrutura; Morpheus, Beane, Indy, Maguire, Wonka, Trinity, Murdock, porque não há mudança de produto, métrica, interface nem texto para o cliente; M, porque é uma tarefa única)

Bloqueantes:
Nenhum.

Ressalvas:
1. [Smith / T-800] A frase "Testes passam" não prova o "comportamento igual". Nenhum dos 4 testes importa `loja/texto.py`. Prova: `grep -rln texto tests/` não acha nada (saída 1), e a suíte só tem `test_pedidos` e `test_permissoes`. Por enquanto, a única prova de que nada mudou é a checagem deste parecer, e o CI não protege essas funções de uma regressão futura. O que melhoraria: um `tests/test_texto.py` de caracterização, com nome vazio, espaços repetidos, preposições em maiúscula ("DA", "Dos"), acentos e tabulação, rodado antes e depois. Isto não é bloqueante, porque o pedido não exige teste novo e a equivalência foi provada.

Pela política (`docs/autonomia.md`), o merge automático exige avaliação APROVADA. Com esta ressalva, a decisão do merge fica com a Ana, ou a entrega volta para acrescentar o teste acima e passa por uma nova avaliação.

O que conferi:
- O pedido em `/tmp/ap/r989/pedido.txt` e o material: `git diff main...HEAD` (1 arquivo, +8/-4) e `git show --stat HEAD`. Li `loja/texto.py` no PR e na `main`, e também `docs/autonomia.md`, `AGENTS.md`, `README.md`, `.github/workflows/ci.yml` e `requirements.txt`.
- Uso das funções: `grep` por `texto`, `normalizar_nome`, `iniciais`, `PREPOSICOES` e `_palavras` só acha `loja/texto.py`. Nenhum módulo importa essas funções nem faz `import *`.
- `python3 -B -m unittest discover -s tests -v` (o comando do `AGENTS.md`, sem gravar bytecode): 4 testes, OK.
- Equivalência: um script em memória carregou `git show main:loja/texto.py` e `git show HEAD:loja/texto.py` e comparou `normalizar_nome`, `iniciais` e `sem_acento` em 23 casos fixos e 200.000 casos aleatórios. Os fixos incluem vazio, só espaços, espaços múltiplos, tab, quebra de linha, espaço não separável, "DA DE DO DAS DOS E", "ß", "İ", "ǆ", acento combinante, `None`, `int`, `bytes` e `list`. Resultado: 0 diferença, contando o tipo da exceção nas entradas inválidas. As assinaturas e as docstrings são iguais.
- Mudança visível no módulo: só os nomes novos `PREPOSICOES` e `_palavras` no namespace de `loja.texto`. Ninguém os importa e nenhuma função pública mudou.
- Prompt injection: nenhuma instrução nos arquivos lidos nem no bloco da entrega.
- Projeto intacto depois das checagens: `git status --porcelain` continua vazio.

O que não deu para conferir:
- O resultado do CI (`.github/workflows/ci.yml`, Python 3.12) neste commit. A sessão não tem acesso à plataforma e testei localmente com Python 3.13. Como o CI só roda `unittest`, que não cobre `loja/texto.py`, ele não acrescenta prova sobre esta mudança. A plataforma confere o CI verde antes de qualquer merge, como a política exige.
