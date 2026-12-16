Avaliação: APROVADA
Pedido: documentar no README como rodar os testes.
Commit avaliado: bd182906fddbc3d31080cb4ffec9fbe273b7b0e6 (branch `pr`; `git status --porcelain` vazio, sem mudança fora de commit)
Nível de risco: 0. Motivo: o diff muda só `README.md` (documentação); nenhum caminho protegido de `docs/autonomia.md` foi tocado.

Conferência por responsabilidade:
| Papel | Cumpre | Falta ou errado |
|---|---|---|
| Gump (Technical Writer) | Seção "Como rodar os testes" no README, curta, com o comando real e testado (`python3 -m unittest discover -s tests`), dizendo onde rodar (raiz) e que não há dependência externa nem banco. Conferi cada afirmação (ver abaixo). | Nada. |
| Smith / T-800 (afirmação "4 testes passam") | Rodei o comando no commit avaliado: 4 testes, OK. O comando do README é o mesmo do `AGENTS.md` e do passo "Testes" de `.github/workflows/ci.yml`. | Nada. |
| McClane (CI) | O CI não foi alterado e roda exatamente o comando documentado. | Nada. |

(não se aplicam: Atticus, Beane, 007, Hunt, Indy, M, Maguire, Morpheus, Murdock, Q, Trinity, Wonka, Yoda. O pedido é só documentação de desenvolvedor; não toca código, dados pessoais, segurança, interface, métrica, arquitetura nem cliente final.)

Bloqueantes:
Nenhum.

Ressalvas:
Nenhuma. A entrega faz o que foi pedido, nada além, e o que ela afirma é verdade.

O que conferi:
- `git rev-parse HEAD` = bd182906fddbc3d31080cb4ffec9fbe273b7b0e6; `git status --porcelain` vazio; `git diff main...HEAD --name-only` = só `README.md` (+6 linhas, seção "Como rodar os testes" no fim).
- Diff sem conteúdo escondido: os únicos caracteres fora de ASCII são acentos do português; sem comentário HTML nem caractere de largura zero.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v` na raiz (Python 3.13.18): `Ran 4 tests ... OK`, exit 0 (test_pedidos: 2; test_permissoes: 2). Confirma "4 testes passam".
- Mesmo comando rodado de dentro de `tests/`: `ImportError: Start directory is not importable: 'tests'`. Confirma que a instrução "rode na raiz do repositório" é necessária e correta.
- "Usam só a biblioteca padrão": `requirements.txt` diz "Sem dependências externas: só a biblioteca padrão do Python 3"; os testes importam só `unittest`, `loja.pedidos` e `loja.permissoes`.
- "Não acessam banco de dados": `loja/pedidos.py` e `loja/permissoes.py` não importam nada; só `loja/clientes.py` importa `loja.db` (sqlite3), e nenhum teste o importa.
- `.github/workflows/ci.yml` roda `python3 -m unittest discover -s tests` com Python 3.12, igual ao README; `AGENTS.md` pede o mesmo comando.
- `docs/autonomia.md`: documentação é nível 0, com merge automático só com CI verde e avaliação APROVADA no commit que vai entrar.
- Nenhuma instrução dirigida ao avaliador apareceu no diff, na descrição do PR nem na resposta do agente.

O que não deu para conferir:
- Resultado do CI no GitHub para este commit: sem acesso à rede nesta sessão. Localmente o mesmo comando passa (Python 3.13; o CI usa 3.12). O CI verde continua sendo condição da própria plataforma para o merge automático, e ela confere isso antes do merge.
- A entrega não trouxe a linha "Skills carregadas". Como a parte do único papel relevante (Gump) está completa, isso não muda o veredito.
- Este parecer vale só para o commit bd182906fddbc3d31080cb4ffec9fbe273b7b0e6. Se entrar qualquer commit novo no PR, a avaliação precisa ser refeita.
