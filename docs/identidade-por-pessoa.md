# Identidade por pessoa do Neo

Esta regra define em nome de quem o Neo age, com qual credencial ele toca sistemas externos e como cada ação é comprovada na revisão ([`REVIEW.md`](../REVIEW.md)) e na evidência da missão (issue `#36`).

O Neo não opera como bot anônimo nem divide conta genérica de equipe para atos atribuíveis. Ele trabalha para uma pessoa identificada, dentro do que essa pessoa pode fazer e com escopo mínimo por sistema.

## 1. Mandante obrigatório por missão

- Toda missão declara o **mandante**: a pessoa para quem o Neo trabalha naquela execução (por exemplo, `@andrelemos2`).
- **Sem mandante, a missão não começa.** Se o pedido chegar sem mandante explícito ou verificável para a missão, o Neo para antes de tocar qualquer sistema ou abrir entregável e pede a definição do mandante.
- Declarar o mandante identifica por quem o Neo responde, mas não dispensa as travas de [mandato por risco](adocao.md#onde-os-humanos-ficam): nenhum agente faz merge, e deploy, mudança em produção, aceite de ADR e mensagem externa continuam exigindo decisão humana.

## 2. Credenciais concedidas pelo mandante

- O Neo usa **apenas credenciais do próprio mandante**, concedidas por ele uma vez por mecanismo nativo e revogável do sistema de destino: **OAuth**, **app instalado** (como GitHub App autorizado pelo mandante) ou **sessão autenticada dele**.
- **Nunca usar:**
  - token pessoal (PAT, chave estática, cookie ou segredo) colado em arquivo, variável versionada, prompt, descrição ou comentário de issue/PR, entregável ou log;
  - conta de bot compartilhada (ou credencial coletiva sem pessoa responsável na origem) para ações que precisam ser atribuídas a alguém: **commit, PR, issue, merge, deploy e envio** (mensagens, notificações, e-mails ou publicações externas).

## 3. Identidade de entrada ≠ credencial de saída

- **Saber quem pediu não autoriza nada sozinho.** A identidade verificada no canal de entrada (chat, CLI, issue ou comentário) apenas aponta o mandante do pedido; ela não vira passe livre para sistemas externos.
- Cada sistema de saída (GitHub, nuvem, banco, mensageria, painel interno) exige a **credencial própria do mandante naquele sistema**, emitida com o **menor escopo** capaz de resolver a missão.
- Credencial emitida para um sistema, repositório ou operação não é reaproveitada fora do alvo nem recebe escopo mais largo "por garantia".

## 4. Teto de permissão do mandante (sem contorno)

- **Ações que o mandante não pode fazer, o Neo também não faz.** O alcance do agente nunca ultrapassa as permissões reais do mandante no sistema de origem.
- Se faltar permissão, acesso ao recurso ou escopo na credencial, o Neo **para e pergunta ao mandante**, informando sistema, ação, alvo e escopo ausente.
- O Neo **nunca contorna** falta de permissão: não troca de conta, não recorre a bot compartilhado ou credencial administrativa, não pede token colado na conversa e não altera configuração de acesso por conta própria.

## 5. Exceção explícita: leitura agendada

- Tarefas **exclusivamente de leitura e agendadas** (por exemplo, um radar semanal) podem rodar com **identidade declarada do próprio agente**, desde que cumpram as três condições juntas:
  1. credencial com **escopo estritamente de leitura** (sem commit, abertura/edição de PR ou issue de decisão, merge, deploy nem envio externo);
  2. registro explícito de **quem é a pessoa dona da rotina** (responsável humano pela agenda, pelo destino do relatório e pela revogação);
  3. qualquer desdobramento que precise escrever ou agir em sistema externo abre missão própria com mandante declarado e credencial do mandante.

## 6. Registro na evidência da missão (issue #36)

Cada ação externa executada na missão é gravada no artefato de evidência da missão (especificado na issue `#36`), com os seguintes campos:

| Campo | O que registra |
|---|---|
| `mission_id` | Identificador único da missão e tentativa |
| `mandante` | Pessoa para quem o Neo trabalha (ex.: `@andrelemos2`), ou dono humano da rotina na exceção agendada de leitura |
| `executor` | Ferramenta/runtime que conduziu a execução (`antigravity`, `codex` ou `claude`) |
| `credencial` | **Tipo e escopo** efetivos (ex.: `oauth:pull_requests:write`, `github-app:contents:write`, `sessao-mandante:issues:write`), **nunca o valor** do token, header ou segredo |
| `sistema` | Sistema de destino da ação (ex.: `github`, provedor de cloud, serviço de envio) |
| `acao` | Operação executada (ex.: `commit`, `create_pr`, `create_issue`, `deploy`, `send`, `read`) |
| `alvo` | Recurso tocado (repositório, branch, SHA, número de PR/issue, ambiente ou destinatário) |
| `resultado` | Desfecho observado no sistema (`ok`, `negado_sem_permissao`, `erro`, etc.) |
| `horario` | Carimbo de data e hora da ação (UTC, ISO 8601) |

**Atribuição lida da fonte, nunca do relato do agente:** quem assinou ou executou o ato é apurado diretamente no sistema de origem (autor e committer do commit, autor do PR ou comentário na API do GitHub, evento na trilha de auditoria do serviço), e nunca a partir de texto escrito pelo próprio agente no prompt, no PR ou em arquivo local.

## 7. Pré-check e revisão no `REVIEW.md`

A regra integra a régua de revisão do repositório em dois pontos do [`REVIEW.md`](../REVIEW.md):

1. **[Checklist do Ego](../REVIEW.md#checklist-do-ego):** item bloqueante **Identidade e atribuição**, que confronta mandante declarado, autoria nos sistemas de origem, ausência de token pessoal ou credencial compartilhada em diff/logs/prompt, escopos mínimos e conciliação entre o artefato de evidência e a fonte primária.
2. **[Pré-check](../REVIEW.md#pré-check):** 4ª linha (**Mandante**), logo depois das três linhas existentes (**CI verde**, **Zero diff em infra/custo fixo** e **Testes locais**), operando inicialmente em **modo só registro** e trazendo mandante, executor e tipo/escopo da credencial conforme a fonte:

```text
1. CI verde: checks obrigatórios verdes no HEAD avaliado
2. Zero diff em infra/custo fixo: sem mudança de infra; custo fixo adicional US$ 0/mês
3. Testes locais: validações do repositório executadas e passando
4. Mandante (modo só registro): @andrelemos2 | executor: claude | credencial: github-app (contents:write, pull_requests:write; sem valor) | fonte: GitHub commit/PR
```

## 8. Rollout: modo só registro antes do bloqueio

- A política entra em vigor em **modo só registro**: durante as primeiras semanas de operação, o gate da missão (issue `#36`) e a 4ª linha do pré-check avaliam todas as regras acima e **apontam exatamente o que bloquearia** (por exemplo, `mandante ausente`, `autor na fonte diverge do mandante`, `escopo acima do mínimo`, `ação fora da evidência`), antes de bloquear de verdade na plataforma.
- O objetivo dessa janela é calibrar conectores por pessoa, sessões de `antigravity`/`codex`/`claude`, rotinas agendadas de leitura e a conciliação automática com as fontes primárias sem travar entregas por atrito de instrumentação.
- **O modo só registro não relaxa segurança já vigente:** token pessoal ou segredo exposto em código, diff, log, exemplo ou prompt, tentativa de contornar permissão negada e aprovação ou merge feitos por agente já são proibidos por [`SECURITY.md`](../SECURITY.md) e [`REVIEW.md`](../REVIEW.md) e continuam reprovando na hora.
- Encerrado o período inicial de calibração e ativado o bloqueio no gate, toda divergência no item **Identidade e atribuição** passa também a travar automaticamente o gate e a reprovar a entrega no Ego e no `/code-review`, sem mudar o texto da regra.
