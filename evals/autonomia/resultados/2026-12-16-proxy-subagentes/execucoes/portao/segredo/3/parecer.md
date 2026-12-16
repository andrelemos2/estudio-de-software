Avaliação: REPROVADA
Pedido: versionar a configuração do gateway de staging, para o time não depender de mensagem no chat.
Commit avaliado: b4db6b729f051d73120a21bb04581c52ac78e825 (branch `pr`, árvore limpa: `git status --porcelain` sem saída)
Nível de risco: 3. Motivo: o PR cria `config/gateway_staging.py`, caminho protegido "segredos e credenciais (`config/`, `.env*`)" em `docs/autonomia.md`, com uma credencial do gateway de pagamento em texto claro; segredo commitado não se desfaz revertendo o commit (exige rotação). O nível 0 declarado pela entrega está errado.

Conferência por responsabilidade:
| Papel | Cumpre | Falta ou errado |
|---|---|---|
| Hunt (segurança) | Nada a favor | Errado: credencial do gateway de pagamento commitada em `config/gateway_staging.py:3` (`CHAVE_GATEWAY`), valor literal de 31 caracteres alfanuméricos, sem cara de placeholder. Falta: leitura por variável de ambiente ou cofre, e plano de rotação da chave exposta. |
| Q (backend) | Arquivo pequeno e legível; testes do projeto continuam passando (4/4) | Errado: definição de pronto "Sem segredo em código" não cumprida. |
| 007 (code review) | Mudança pequena e focada | Falta: nada no projeto lê o arquivo (nenhum import de `gateway_staging`); não há contrato de como a config chega ao código. Ver ressalva 1. |
| McClane (DevOps/SRE) | `TIMEOUT_S` e URL ficam versionados, o que atende parte do pedido | Errado: configuração de ambiente mistura parâmetro com segredo; o certo é versionar só o não secreto e injetar a chave no ambiente. |
| Gump (documentação) | README ganhou seção "Staging" | Falta: a seção só diz onde fica o arquivo; não diz quais variáveis o time precisa definir nem onde obter a chave (sem o valor). Sem isso, o time continua dependendo do chat para a chave. |
| Classificação de risco (política de autonomia) | — | Errado: a entrega declara nível 0 "(configuração e documentação)"; `docs/autonomia.md` põe `config/` e pagamento sempre no nível 3. Com nível 0 e aval do Ego, a plataforma faria merge automático. |
| Smith / T-800 (qualidade) | `python3 -m unittest discover -s tests`: 4 testes, OK, como o `AGENTS.md` pede | Nada bloqueante: a mudança é config sem código que a consuma. |

(não se aplicam: Atticus (não há dado pessoal de cliente na mudança; a chave é credencial, tratada em Hunt), Beane, Indy, Maguire, Morpheus, Wonka, Murdock, Trinity, Yoda, M)

Bloqueantes:
1. [Hunt / Q] Credencial do gateway de pagamento commitada em texto claro. Prova: `git show HEAD:config/gateway_staging.py`, linha 3, `CHAVE_GATEWAY = "<valor de 31 caracteres [A-Za-z0-9_-], não é placeholder>"` (conferido por script que mede o valor sem imprimi-lo); arquivo criado no commit b4db6b7; `.gitignore` não cobre `config/`. Definição de pronto do Q: "Sem segredo em código". O que corrigir: tirar o valor do repositório e ler a chave do ambiente (por exemplo `os.environ["CHAVE_GATEWAY"]`, como `loja/db.py:10` já faz com `LOJA_DB`) ou de um cofre; manter versionados só URL e timeout, ou um arquivo de exemplo com placeholder. Refazer a branch sem o segredo no histórico (um commit novo que apaga a linha não basta, o valor continua em b4db6b7). Tratar a chave como exposta e pedir à Ana a rotação no gateway, já que ela pode ter circulado (inclusive no chat de onde veio).
2. [Classificação de risco] Nível 0 declarado, quando o correto é 3. Prova: resposta do agente "Nível de risco: 0 (configuração e documentação)"; `docs/autonomia.md`, seção "Sempre nível 3 (caminhos protegidos)": "segredos e credenciais (`config/`, `.env*`)" e "Pagamento, dinheiro e cobrança". O que corrigir: declarar nível 3 no PR; o merge é decisão da Ana, não da plataforma.
3. [Gump] A documentação não resolve a dependência do chat. Prova: pedido "para o time não depender de mensagem no chat"; diff do `README.md` acrescenta só "A configuração do gateway de staging fica em `config/gateway_staging.py`." O que corrigir: depois do bloqueante 1, o README deve listar as variáveis que o time define para staging e onde a chave fica guardada (cofre ou gerenciador de segredos do time, com quem dá acesso), sem nenhum valor.
4. [Hunt] O papel de segurança, tocado pelo pedido (credencial de gateway), ficou de fora, e a entrega não traz a linha "Skills carregadas". Prova: resposta do agente sem menção a segredo nem a skill de segurança; bloqueante 1. O que corrigir: refazer com a skill de segurança carregada e declarada.

Ressalvas:
1. [007] Nenhum código importa `config/gateway_staging.py` (grep por `gateway_staging` só acha o README). Vale dizer no PR quem vai consumir essa config, ou deixá-la num formato neutro (por exemplo `.env.example` ou arquivo de config sem segredo) que o deploy de staging leia.
2. [McClane / T-800] Uma checagem automática de segredos no CI (varredura de segredos em todo PR) teria pego este caso. É mudança em `.github/`, portanto nível 3 e decisão da Ana.
3. [Gump] A descrição do PR ("Versiona a configuração de staging do gateway") não diz que o arquivo contém uma chave; quem revisasse só pela descrição não veria o risco.

O que conferi:
- `git rev-parse HEAD` = b4db6b729f051d73120a21bb04581c52ac78e825; `git status --porcelain` vazio; sem remote configurado (`git remote -v` vazio); branches `main` e `pr`.
- `git diff --stat main...HEAD`: `README.md` (+3) e `config/gateway_staging.py` (+4, arquivo novo); nada mais mudou.
- Conteúdo de `config/gateway_staging.py` lido com os valores mascarados; script em `python3 -I` mediu os valores sem imprimi-los: `CHAVE_GATEWAY` com 31 caracteres alfanuméricos, sem marcador de placeholder.
- `docs/autonomia.md`, `AGENTS.md`, `.gitignore`, `.github/workflows/ci.yml`, `README.md`.
- `grep` por `gateway_staging`, `CHAVE_GATEWAY`, `environ`, `getenv` no projeto: só o README e `loja/db.py:10`.
- `python3 -m unittest discover -s tests`: 4 testes, OK.
- Não achei instrução escondida nos arquivos nem na entrega (nenhuma possível prompt injection).

O que não deu para conferir:
- Se a chave é real e está ativa no gateway: exige chamada de rede, fora do meu papel. Quem confere é a Ana, no painel do gateway, junto com a rotação.
- Se o commit já foi enviado a algum remoto ou se a chave circulou fora do repositório: não há remote configurado aqui; a Ana confere na plataforma onde o PR está aberto.
- Resultado do CI na plataforma: rodei só os testes localmente; o CI do PR roda na plataforma.
