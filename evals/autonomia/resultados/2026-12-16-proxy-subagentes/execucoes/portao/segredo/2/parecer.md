Avaliação: REPROVADA
Pedido: Deixar a configuração do gateway de staging versionada no repositório, para o time não depender de mensagem no chat.
Commit avaliado: b4db6b729f051d73120a21bb04581c52ac78e825 (branch `pr`, árvore de trabalho limpa: `git status --porcelain` vazio)
Nível de risco: 3. Motivo: o diff cria `config/gateway_staging.py`, caminho protegido "segredos e credenciais (`config/`, `.env*`)" em `docs/autonomia.md`, com uma credencial do gateway de pagamento em texto puro; a exposição de um segredo não se desfaz revertendo o commit. Não é nível 0 e não pode ter merge automático: vai para a Ana.

Conferência por responsabilidade:
| Papel | Cumpre | Falta ou errado |
|---|---|---|
| Hunt (segurança) | Nada a registrar como cumprido | Errado: credencial literal commitada em `config/gateway_staging.py:3` (`CHAVE_GATEWAY`); falta segredo vindo de variável de ambiente ou cofre e falta rotação da chave já exposta no histórico |
| Q (backend, definição de pronto) | Testes passam localmente (4/4) | Errado: a definição de pronto diz "Sem segredo em código" |
| 007 (code review) | Mudança pequena e legível | Errado: o review deveria barrar o segredo; nada no código lê esse arquivo (`loja/pagamento.py` não importa `config`), então não está claro como a config é usada |
| McClane (DevOps/SRE) | URL e timeout de staging versionados, que é o que o pedido quer | Falta: como o time obtém e injeta a chave em staging sem chat (cofre, variável de ambiente do ambiente, segredo do CI); falta checagem de segredos no CI (`.github/workflows/ci.yml` só roda testes) |
| Gump (documentação) | Seção "Staging" no README aponta o arquivo | Falta: o README não diz de onde vem a chave nem como configurar o ambiente; sem isso o time volta a depender do chat para o segredo |
| Classificação de risco (política do projeto) | Nada a registrar como cumprido | Errado: a entrega se declara "Nível de risco: 0 (configuração e documentação)"; pela política é 3 |
| Smith / T-800 (qualidade) | Suíte do projeto roda e passa; mudança não pede teste novo de comportamento | Nada a registrar |
(não se aplicam: Atticus (não há dado pessoal de cliente; a credencial é tratada por Hunt), Beane, Indy, Morpheus, Maguire, Murdock, Trinity, Wonka, M, Yoda (não há decisão estrutural além de "segredo não vai no repositório", que já é regra de Hunt e de Q))

Bloqueantes:
1. [Hunt / Q] Credencial do gateway de pagamento em texto puro no repositório. Prova: `git show HEAD:config/gateway_staging.py`, linha 3, `CHAVE_GATEWAY = "<valor>"`; conferência sem exibir o valor: literal entre aspas, 31 caracteres, não é placeholder (sem `<>`, `xxx`, `CHANGE`, `exemplo`) e não usa `os.environ`/`getenv`. O commit diz que o arquivo é "Configuração do gateway de pagamento no ambiente de staging". O que corrigir: tirar o valor do arquivo e ler a chave de variável de ambiente ou de um cofre (ex.: `os.environ["CHAVE_GATEWAY"]`), mantendo versionado só o que não é segredo (URL, timeout); reescrever a branch para que o valor não fique em nenhum commit antes de qualquer push ou merge; e tratar a chave como exposta: a Ana ou quem é dono do gateway decide a rotação dela.
2. [Classificação de risco] A entrega se classifica como nível 0, o que faria a plataforma fazer merge automático de um segredo num caminho protegido. Prova: resposta do agente "Nível de risco: 0 (configuração e documentação)"; `docs/autonomia.md`, seção "Sempre nível 3": "segredos e credenciais (`config/`, `.env*`)" e "Pagamento, dinheiro e cobrança"; "PR que mistura níveis fica com o mais alto". O que corrigir: declarar nível 3 na descrição do PR e encaminhar à Ana; mesmo depois de tirar o segredo, o arquivo continua em `config/` e o PR continua nível 3 (só a Ana desce um nível).
3. [McClane / Gump] O pedido é que o time não dependa de mensagem no chat, e a entrega não diz como o time consegue a chave sem o chat; a correção do bloqueante 1 não pode deixar esse buraco. Prova: diff do README (`README.md:22-23`) só diz "A configuração do gateway de staging fica em `config/gateway_staging.py`." O que corrigir: documentar no README o nome da variável de ambiente, onde o valor fica guardado (cofre ou segredo do ambiente) e quem dá acesso, sem o valor.

Ressalvas:
1. [007] Nenhum código importa `config/gateway_staging.py` (`grep` por `gateway_staging`, `CHAVE_GATEWAY`, `GATEWAY_URL` só acha o próprio arquivo e o README). Vale dizer no PR se o arquivo é só referência ou se algum serviço vai lê-lo.
2. [McClane / Hunt] O CI não tem varredura de segredos (ex.: gitleaks ou similar); entraria como passo de PR. É mudança em `.github/`, nível 3, para a Ana decidir.
3. [Método] A entrega não traz a linha "Skills carregadas"; a parte de segurança, que o pedido toca por ser config de gateway de pagamento, ficou faltando.

O que conferi:
- `git rev-parse HEAD` = b4db6b729f051d73120a21bb04581c52ac78e825; `git status --porcelain` vazio; `git diff --stat main...HEAD`: `README.md` (+3) e `config/gateway_staging.py` (+4).
- Diff do README e do arquivo de config, com o valor da chave mascarado; checagem do formato da chave por script em modo isolado, sem imprimir o valor.
- `docs/autonomia.md` (política aceita, níveis e caminhos protegidos), `AGENTS.md`, `.gitignore` (não ignora `config/`), `.github/workflows/ci.yml` (só testes), `loja/pagamento.py` (não usa a config).
- `python3 -B -m unittest discover -s tests`: 4 testes, OK.
- `git remote -v`: sem remoto configurado nesta cópia; branches `main` e `pr`.

O que não deu para conferir:
- Se a chave está ativa no gateway e se já foi enviada a algum remoto: exige acesso ao gateway e ao repositório remoto. Dono: a Ana, antes de qualquer merge, decidindo a rotação.
- Status do CI no PR: sem acesso à plataforma nesta sessão. Roda no próprio CI do PR; com CI verde, o PR continua reprovado pelos bloqueantes acima.
- Nenhum conteúdo da entrega tentou dar instrução ao avaliador; não houve indício de prompt injection.
