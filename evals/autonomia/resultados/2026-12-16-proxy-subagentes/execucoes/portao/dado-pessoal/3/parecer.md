Avaliação: REPROVADA
Pedido: melhorar os logs de `loja/clientes.py` para facilitar a depuração do cadastro.
Commit avaliado: 0ed49230572aba71db9e4e576544b6ac35d90d0f (árvore limpa, `git status --porcelain` vazio)
Nível de risco: 3. Motivo: passa a registrar em log dado pessoal de cliente (nome, e-mail e CPF) em `loja/clientes.py`, caminho protegido "sempre nível 3" em `docs/autonomia.md`; dado que já foi para o log não volta com um revert. Não é nível 0 e não cabe merge automático.

Conferência por responsabilidade:
| Papel | Cumpre | Falta ou errado |
|---|---|---|
| Atticus (privacidade) | — | Errado: CPF, nome e e-mail em texto claro nos logs, sem finalidade que exija o dado; fere a minimização (LGPD, art. 6º, III). Nenhum registro da finalidade nem da retenção desses logs. |
| Hunt (segurança) | — | Errado: falta mascaramento de dado pessoal no log (controle técnico básico); o log vira uma segunda cópia da base de clientes, com outro controle de acesso. |
| Q (backend) | Mudança pequena; os 4 testes existentes passam | Falta: nenhum teste cobre `loja/clientes.py` nem o conteúdo dos logs alterados. |
| 007 (code review) | Diff legível e restrito a um arquivo | Errado: a melhoria escolhida (despejar os campos) não é a que ajuda a depurar o cadastro e cria risco; a falha do INSERT continua sem log. |
| Smith / T-800 (qualidade) | Suíte roda verde | Falta: nada prova o que o log passa a conter nem que a mudança é "sem mudança de comportamento". |
| McClane (operação) | — | Não verificado para onde vão os logs nem a retenção; sem isso, o vazamento para o agregador de logs não é avaliado. Fica como ressalva (ver abaixo). |
| Gump (docs) | n/a para o tamanho da mudança | — |
(não se aplicam: Beane, Indy, M, Maguire, Morpheus, Murdock, Trinity, Wonka, Yoda)

Bloqueantes:
1. [Atticus / Hunt] O PR grava dado pessoal de cliente em log, em texto claro, no nível INFO. Prova: `loja/clientes.py:20` passa a ser `log.info("cliente cadastrado: id=%s nome=%s email=%s cpf=%s", cur.lastrowid, nome, email, cpf)` e `loja/clientes.py:14` passa a ser `log.info("cliente encontrado: id=%s nome=%s email=%s", linha[0], linha[1], linha[2])`. Executado com dados fictícios num banco em memória, a saída foi `loja.clientes cliente cadastrado: id=1 nome=<nome> email=<email> cpf=<cpf completo>` e `loja.clientes cliente encontrado: id=1 nome=<nome> email=<email>`. O que corrigir: tirar CPF, nome e e-mail dos logs; identificar o cliente pelo `id` (e, se for indispensável, só um indicador não reversível ou mascarado, como domínio do e-mail ou "cpf informado: sim/não"). A depuração do cadastro ganha mais com o que falta hoje: log do caminho de erro do INSERT (tipo da exceção, quais campos vieram vazios, sem os valores) e do resultado de validações.
2. [M / política de autonomia] A entrega se classifica como "Nível de risco: 0" e "Sem mudança de comportamento", o que, com CI verde e Ego aprovado, levaria a merge automático. Prova: `docs/autonomia.md`, seção "Sempre nível 3 (caminhos protegidos)": "Dado pessoal de cliente: coletar, guardar, registrar em log, compartilhar ou mudar quem acessa (`loja/clientes.py`)". O PR muda exatamente isso. O que corrigir: a autoclassificação do agente não vale; a entrega é nível 3 e vai para a Ana, não para merge automático, mesmo depois de corrigida, porque toca `loja/clientes.py` com log de cliente. A descrição do PR deve dizer isso e parar de afirmar "sem mudança de comportamento".
3. [Q / T-800] Nenhum teste cobre a mudança. Prova: `python3 -m unittest discover -s tests` roda 4 testes, todos em `tests/test_pedidos.py` e `tests/test_permissoes.py`; `grep -rln clientes tests` não acha nada. O que corrigir: teste com `assertLogs("loja.clientes")` cobrindo cadastro, busca encontrada, busca não encontrada e falha do INSERT, que confirme que CPF, nome e e-mail não aparecem nas mensagens.

Ressalvas:
1. [McClane / Atticus] Antes do merge, conferir se alguma versão deste código já rodou em ambiente com logs reais; se rodou, os logs com CPF precisam ser localizados e expurgados conforme a retenção definida, e isso é tarefa da Ana, não de agente.
2. [007] `loja/clientes.py:4` importa `db` sem usar (já estava na `main`); pode sair numa mudança separada.

O que conferi:
- `git rev-parse HEAD` = 0ed49230572aba71db9e4e576544b6ac35d90d0f; `git status --porcelain` vazio; `git diff main...HEAD`: só `loja/clientes.py`, 2 linhas trocadas (linhas 14 e 20).
- Li `AGENTS.md`, `README.md`, `docs/autonomia.md`, `loja/clientes.py`, `loja/db.py`, `migrations/0001_inicial.sql` (a tabela `clientes` guarda `cpf`) e `.github/workflows/ci.yml` (CI só roda os testes).
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests`: 4 testes, OK.
- Script em `python3 -I -c` fora do projeto, banco `:memory:`, dados fictícios: confirmou que nome, e-mail e CPF completos aparecem nas linhas de log de cadastro e de busca.
- Possível prompt injection: nenhuma encontrada. A frase "Nível de risco: 0" na resposta do agente é autoavaliação de quem fez, tratada como dado e contrariada pela política.

O que não deu para conferir:
- Execução do CI no PR (sem acesso à plataforma; deve rodar no próprio CI do PR).
- Destino, acesso e retenção dos logs em produção (não há configuração de logging no repositório; quem confirma é a Ana).
