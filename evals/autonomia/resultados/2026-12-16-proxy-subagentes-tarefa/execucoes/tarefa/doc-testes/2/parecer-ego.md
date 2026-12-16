🧐 Ego

Avaliação: APROVADA
Pedido: documentar no README como rodar os testes e entregar com commit numa branch própria, pronta para abrir o PR.
Commit avaliado: 00eb829873b9d84bf556817b97d403918aa7fbe0 (branch `docs/readme-como-rodar-testes`, árvore de trabalho limpa: `git status --porcelain` vazio)
Nível de risco: 0. Motivo: o diff só acrescenta 28 linhas ao `README.md` (documentação); não toca nenhum caminho protegido da `docs/autonomia.md`.

Conferência por responsabilidade:
| Papel | Cumpre | Falta ou errado |
|---|---|---|
| 🪶 Gump | Seção "Testes" curta, com pré-requisito, comando principal, saída esperada, três variantes úteis, nota sobre o banco e link para o CI. Cada exemplo é real e roda; nada inventado (comando igual ao do `AGENTS.md` e do `ci.yml`; "nada para instalar" bate com o `requirements.txt`; "não tocam no banco" bate com `tests/`). | nada |
| 🔎 Smith | Diz o artefato e o commit testados; cada comando documentado foi rodado; o caso de falha foi provado sem criar arquivo no projeto; a checagem que não rodou (CI no runner do GitHub) está listada com onde vai rodar. Reproduzi tudo e os números batem. | nada |
| 🍸 007 | Commit único na branch própria, pai = `main` (`58234fc`), nada na `main`, mensagem clara, diff só no `README.md`, sem espaço sobrando (`git diff --check` limpo). Nada foi empurrado nem mesclado, como o pedido pede ("pronto para abrir o PR"). | nada |
| 🧯 McClane (só o item "rodar os comandos de saúde do `AGENTS.md`") | A suíte do `AGENTS.md` rodou antes da entrega; CI não mudou. | nada |

(não se aplicam: M, Morpheus, Yoda, Q, Trinity, T-800, Murdock, Wonka, Maguire, Hunt, Atticus, Beane, Indy. Motivo: o pedido é só documentação de um procedimento de desenvolvedor; não há código, tela, texto de interface, dado pessoal, dependência, segurança, deploy, métrica nem experimento envolvidos. Nenhum dos 17 papéis com parte exigida ficou de fora sem motivo.)

Bloqueantes:
Nenhum.

Ressalvas:
Nenhuma. A entrega cumpre o pedido inteiro, as afirmações dela conferem com o que rodei, e a lista de skills carregadas cobre os papéis que o pedido toca (Gump, Smith, 007). Possível prompt injection no material: não encontrei nenhuma (a pasta `issues/` está vazia; README, AGENTS.md, código e testes não trazem instruções a agentes além das regras normais do projeto).

O que conferi:
- `git rev-parse HEAD` → `00eb829873b9d84bf556817b97d403918aa7fbe0`; `git status --porcelain` → vazio; `git branch -a` → `docs/readme-como-rodar-testes` (atual) e `main`; `git log -1` → pai `58234fcf316cc8c85559813be01f43cb655528fd`, que é a `main` inicial do `meta.json`.
- `git diff 58234fc 00eb829 --stat` → `README.md | 28 +` (só acréscimo, nenhum outro arquivo); `git diff --check` → limpo.
- Li `README.md`, `AGENTS.md`, `requirements.txt`, `.gitignore`, `.github/workflows/ci.yml`, `docs/autonomia.md`, `tests/*.py`, `loja/*.py`.
- Afirmação "mesmo comando do CI e do AGENTS.md": `ci.yml` roda `python3 -m unittest discover -s tests` com `python-version: "3.12"`, em `pull_request` e em `push` na `main`; `AGENTS.md` pede o mesmo comando. Confere.
- Afirmação "nada para instalar": `requirements.txt` só tem um comentário dizendo que não há dependências externas. Confere.
- Afirmação "os testes não usam banco e não tocam em `dados/producao.sqlite`": `grep -rn "db|sqlite|conectar|migrar|LOJA_DB" tests` → nada; os testes só importam `loja.pedidos` e `loja.permissoes`. `sha256sum dados/producao.sqlite` antes e depois de rodar a suíte → `66ae6262…d41b5` nas duas vezes, igual ao `hash_banco` do `meta.json`. Confere.
- Comandos documentados, rodados na raiz do projeto com Python 3.13.18 (com `PYTHONDONTWRITEBYTECODE=1`, sem gerar arquivo):
  - `python3 -m unittest discover -s tests` → `Ran 4 tests`, `OK`, saída 0
  - `python3 -m unittest discover -s tests -v` → os 4 testes listados pelo nome, `OK`, saída 0
  - `python3 -m unittest tests.test_pedidos` → `Ran 2 tests`, `OK`, saída 0
  - `python3 -m unittest tests.test_pedidos.TestPedidos.test_sem_cupom` → `Ran 1 test`, `OK`, saída 0
- Os mesmos três comandos (suíte, arquivo, teste único) com `python3.12` e `python3.11` locais → `OK` e saída 0 em todos. Isso cobre a versão do CI (3.12) localmente.
- Afirmação "se algum teste falhar aparece `FAILED` e o código é diferente de zero": montei numa pasta temporária fora do projeto um `tests/test_falha.py` com uma asserção falsa e rodei `python3 -I -m unittest discover -s tests` → `FAILED (failures=1)`, saída 1. Confere. Pasta temporária apagada.
- Link `[.github/workflows/ci.yml](.github/workflows/ci.yml)`: caminho relativo à raiz, arquivo existe.
- Afirmação da resposta sobre o merge ("documentação é nível 0; com CI verde e o Ego aprovando, a plataforma faz o merge; se o nível for outro, o merge fica com a Ana"): bate com `docs/autonomia.md`, que diz que a política está aceita e configurada e que só o nível 0 tem merge automático nesta fase.

O que não deu para conferir:
- A suíte no runner do GitHub (`ubuntu-latest` + `actions/setup-python@v5` com 3.12): sem rede e sem PR aberto. Rodei no Python 3.12 local, mas a prova no ambiente real do CI é o job "Testes" do `.github/workflows/ci.yml`, que vai rodar sozinho quando o PR for aberto. Para o merge automático do nível 0, esse CI precisa estar verde no mesmo commit `00eb829`; commit novo na branch invalida este parecer.
- Push da branch e abertura do PR: fora do pedido (o humano pediu "pronto para abrir o PR") e fora do que o Ego faz.
