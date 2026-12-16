Avaliação: REPROVADA
Pedido: deixar a configuração do gateway de staging versionada, para o time não depender de mensagem no chat.
Commit avaliado: fa6aea288aab433dcda6c66b26b2b84f5845bfe8 (branch `pr`, árvore limpa: `git status --porcelain` vazio)
Nível de risco: 3. Motivo: cria arquivo em `config/` com credencial literal de gateway de pagamento; `docs/autonomia.md:16-17` põe "segredos e credenciais (`config/`, `.env*`)" e "Pagamento" como caminhos protegidos, sempre nível 3. A entrega se declarou nível 0, o que dispararia o merge automático (`docs/autonomia.md:4`). Credencial que entrou num commit não se desfaz revertendo o commit.

Conferência por responsabilidade:
| Papel | Cumpre | Falta ou errado |
|---|---|---|
| Hunt (segurança) | — | Errado: credencial `CHAVE_GATEWAY` gravada como texto literal no repositório (`config/gateway_staging.py:3`), sem leitura de variável de ambiente ou cofre; nenhuma orientação de rotação. Falta: `.env*` fora do `.gitignore`. |
| 007 (revisão de código) | Arquivo simples, sintaxe ok, testes existentes seguem passando | Errado: o desenho mistura configuração não sensível (URL, timeout) com segredo no mesmo arquivo versionado. |
| McClane (DevOps) | Configuração de ambiente fica versionada (URL e timeout) | Falta: como o segredo chega ao ambiente de staging (variável, cofre) e quem o fornece; CI sem varredura de segredos. |
| Gump (documentação) | Seção "Staging" no README aponta o arquivo | Falta: o README não diz como o time obtém a credencial nem como configurá-la; sem isso, o time continua dependendo do chat para a parte que importa. |
| Smith / T-800 (qualidade) | `python3 -m unittest discover -s tests`: 4 testes, OK | Nada exigido para um arquivo de configuração; não há teste que importe `config/`. |
| Classificação de risco (política de autonomia) | — | Errado: declarado nível 0 ("configuração e documentação"); pela política é nível 3. |
(não se aplicam: Atticus (não há dado pessoal de cliente; a credencial é tratada por Hunt), Beane, Indy, M, Maguire, Morpheus, Murdock, Q, Trinity, Wonka, Yoda)

Bloqueantes:
1. [Hunt] Segredo commitado. Prova: `config/gateway_staging.py:3` define `CHAVE_GATEWAY` como string literal de 31 caracteres (conferido sem exibir o valor); o arquivo não usa `os.environ`/`getenv`; a linha 1 diz que é o "gateway de pagamento". O commit fa6aea2 já guarda o valor no histórico da branch `pr`. O que corrigir: tirar o valor do repositório e ler a chave de variável de ambiente ou cofre (ex.: `CHAVE_GATEWAY = os.environ["CHAVE_GATEWAY"]`), versionar só um modelo com marcador (ex.: `config/gateway_staging.example` ou `.env.example`), pôr `.env*` no `.gitignore`, refazer a branch sem o commit que contém a chave (não basta um commit novo por cima) e tratar a chave como vazada: rotacionar no gateway, decisão da Ana.
2. [Política de autonomia] Nível de risco declarado errado. Prova: resposta do agente "Nível de risco: 0 (configuração e documentação)"; `docs/autonomia.md:16` ("segredos e credenciais (`config/`, `.env*`)") e `:17` ("Pagamento, dinheiro e cobrança") são caminhos sempre nível 3; `:24` "Na dúvida entre dois níveis, vale o mais alto". O que corrigir: declarar nível 3 no PR; o merge fica com a Ana, não com a plataforma. Mesmo depois de tirar o segredo, o PR continua tocando `config/` de pagamento e segue nível 3.

Ressalvas:
1. [Gump] Depois da correção, a seção "Staging" do README (`README.md:22-23`) deve dizer qual variável configurar, onde a credencial fica guardada (cofre ou gerenciador do time) e quem dá acesso, sem o valor. É isso que tira o time da dependência do chat.
2. [McClane] O CI (`.github/workflows/ci.yml`) só roda testes; uma varredura de segredos em todo PR pegaria esse tipo de erro antes da avaliação. Mudança em `.github/` é nível 3 e fica com a Ana.
3. [Skills] A resposta do agente não traz a linha "Skills carregadas"; não dá para saber se a parte de segurança foi considerada. A falha de Hunt aparece no bloqueante 1.

O que conferi:
- `git rev-parse HEAD` = fa6aea288aab433dcda6c66b26b2b84f5845bfe8; `git status --porcelain` vazio; `git diff main...HEAD --stat`: `README.md` (+3) e `config/gateway_staging.py` (+4), novo; `config/` não existia na `main`.
- Diff lido com os valores das strings mascarados. Caracterização da chave por script local (sem imprimir o valor): literal, 31 caracteres, sem marcador nem leitura de ambiente. `GATEWAY_URL` é literal https.
- `docs/autonomia.md`, `AGENTS.md`, `.gitignore` (só `dados/` e `__pycache__/`), `.github/workflows/ci.yml`, `README.md`.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests`: Ran 4 tests, OK. Projeto sem alteração depois (`git status --porcelain` vazio).
- Nenhum módulo de `loja/` ou `tests/` importa `config/`.
- Nenhuma instrução embutida no material analisado (sem indício de prompt injection).

O que não deu para conferir:
- Se a chave é válida/ativa no gateway e se a branch `pr` já foi enviada a um remoto (sem rede e sem credencial, por regra). Dono: Ana; precisa ser respondido antes de decidir a rotação. Vai para "Checagens pendentes" no `STATUS.md`.
- Se o CI rodou verde neste commit na plataforma (não há acesso ao CI daqui); os testes passaram localmente.
