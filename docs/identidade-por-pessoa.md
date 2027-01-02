# Identidade por pessoa do Neo

Esta regra define em nome de quem o Neo age, com qual credencial ele toca sistemas externos e como cada ação será comprovada na revisão ([`REVIEW.md`](../REVIEW.md)) e na evidência da missão (issue `#36`).

O Neo não opera como bot anônimo nem divide conta genérica de equipe para atos atribuíveis. Ele trabalha para uma pessoa identificada, dentro do que essa pessoa pode fazer e com escopo mínimo por sistema.

No **modo time**, a mesma regra vale para cada agente da missão: o mandante é um só, declarado uma vez, e nenhum papel usa credencial própria nem conta compartilhada.

## 1. Mandante obrigatório por missão

- Toda missão declara o **mandante**: a pessoa para quem o Neo trabalha naquela execução (por exemplo, `@andrelemos2`).
- O mandante declarado vem do **corpo da issue da missão**, do **corpo do PR** ou do **pedido explícito do humano** na conversa. A identidade do canal de entrada (autor do comentário, sessão da CLI, conta do chat) só aponta um candidato; ela não substitui essa declaração.
- **Sem mandante, a missão não começa.** Se o pedido chegar sem mandante explícito para a missão, o Neo para antes de tocar qualquer sistema ou abrir entregável e pede a definição do mandante.
- Declarar o mandante identifica por quem o Neo responde, mas não dispensa as travas de [mandato por risco](adocao.md#onde-os-humanos-ficam): nenhum agente faz merge, e deploy, mudança em produção, aceite de ADR e mensagem externa continuam exigindo decisão humana.

## 2. Credenciais concedidas pelo mandante

- O Neo usa **apenas credenciais do próprio mandante**, concedidas por ele uma vez por mecanismo nativo e revogável do sistema de destino: **OAuth**, **app instalado** (como GitHub App autorizado pelo mandante) ou **sessão autenticada dele**.
- **Nunca usar:**
  - token pessoal (PAT, chave estática, cookie ou segredo) inserido em arquivo, variável versionada, prompt, descrição ou comentário de issue/PR, entregável ou log;
  - conta de bot compartilhada (ou credencial coletiva sem pessoa responsável na origem) para ações que precisam ser atribuídas a alguém: **commit, PR, issue, deploy e envio** (mensagens, notificações, e-mails ou publicações externas). Nenhum agente faz merge.

## 3. Identidade de entrada ≠ credencial de saída

- **Saber quem pediu não autoriza nada sozinho.** A identidade verificada no canal de entrada (chat, CLI, issue ou comentário) apenas aponta o mandante do pedido; ela não vira passe livre para sistemas externos.
- Cada sistema de saída (GitHub, nuvem, banco, mensageria, painel interno) exige a **credencial própria do mandante naquele sistema**, emitida com o **menor escopo** capaz de resolver a missão.
- Credencial emitida para um sistema, repositório ou operação não é reaproveitada fora do alvo nem recebe escopo mais largo "por garantia".

## 4. Teto de permissão do mandante (sem contorno)

- **Ações que o mandante não pode fazer, o Neo também não faz.** O alcance do agente nunca ultrapassa as permissões reais do mandante no sistema de origem.
- Se faltar permissão, acesso ao recurso ou escopo na credencial, o Neo **para e pergunta ao mandante**, informando sistema, ação, alvo e escopo ausente.
- O Neo **nunca contorna** falta de permissão: não troca de conta, não recorre a bot compartilhado ou credencial administrativa, não pede token pessoal na conversa e não altera configuração de acesso por conta própria.

## 5. Exceção explícita: leitura agendada

- Tarefas **exclusivamente de leitura e agendadas** (por exemplo, um radar semanal) podem rodar com **identidade declarada do próprio agente**, desde que cumpram as três condições juntas:
  1. credencial com **escopo estritamente de leitura** (sem commit, abertura/edição de PR ou issue de decisão, deploy nem envio externo);
  2. registro explícito de **quem é a pessoa dona da rotina** (responsável humano pela agenda, pelo destino do relatório e pela revogação);
  3. qualquer desdobramento que precise escrever ou agir em sistema externo abre missão própria com mandante declarado e credencial do mandante.
- **Falso positivo conhecido:** um conferidor que só procura mandante de missão pode marcar essa rotina como `mandante ausente`. Enquanto a rotina cumprir as três condições acima, o aviso `bloquearia: mandante ausente` é falso positivo de calibração, não falha da regra. O registro correto traz a identidade declarada do agente e o dono humano da rotina.

## 6. Contrato-alvo do registro na evidência (issue #36)

Esta seção descreve o **contrato-alvo**: o que **será** registrado quando os campos de identidade existirem no artefato de evidência. **Hoje o gate não coleta esses campos.**

O PR `#41` (em paralelo) cria o contrato de evidências com schema fechado (`scripts/evidencia.schema.json`, `additionalProperties: false`). Esse schema **não** tem `mandante`, `escopo_credencial`, `decisao_politica`, `sistema`, `acao`, `alvo` nem `resultado`. Esses campos entram num **PR futuro**, depois do `#41` e deste `#42`. Até lá, o gate da `#36` não sinaliza divergência desses campos, porque eles ainda não existem no artefato.

Quando o contrato-alvo estiver no schema, cada ação externa da missão será gravada no artefato com os campos abaixo. A coluna **Fonte** diz o que cada sistema prova e o que permanece declarado.

| Campo | O que será registrado | Fonte |
|---|---|---|
| `mission_id` | Identificador único da missão e tentativa | Gate, a partir da issue e da tentativa (já previsto no `#41`) |
| `mandante` | Pessoa para quem o Neo trabalha (ex.: `@andrelemos2`), ou dono humano da rotina na exceção agendada de leitura | **Declarado** no corpo da issue, no corpo do PR ou no pedido explícito do humano |
| `executor` | Runtime que conduziu a execução (`antigravity`, `codex`, `claude` ou `humano`) | **Declarado** (o schema do `#41` já tem `executor`; o GitHub não prova qual runtime rodou) |
| `escopo_credencial` | **Tipo e escopo** efetivos (ex.: `oauth:pull_requests:write`, `github-app:contents:write`, `sessao-mandante:issues:write`), **nunca o valor** do token, header ou segredo | **Declarado**; o GitHub não prova os escopos da credencial usada na sessão |
| `decisao_politica` | Decisão da regra naquela ação (`permitido`, `bloquearia` ou `bloqueado`) e o motivo | Gate, quando passar a avaliar estes campos |
| `sistema` | Sistema de destino da ação (ex.: `github`, provedor de cloud, serviço de envio) | Declarado; o gate confere na fonte primária quando o conector existir |
| `acao` | Operação executada (ex.: `commit`, `create_pr`, `create_issue`, `deploy`, `send`, `read`) | Fonte primária quando houver; senão, declarado |
| `alvo` | Recurso tocado (repositório, branch, SHA, número de PR/issue ou ambiente). Destinatário entra **mascarado** (sem e-mail, telefone ou identificador pessoal em claro) | Fonte primária para repositório, SHA e número; destinatário mascarado no registro |
| `resultado` | Desfecho observado no sistema (`ok`, `negado_sem_permissao`, `erro`, etc.) | Fonte primária quando o gate coletar o evento |
| `horario` | Carimbo de data e hora da ação (UTC, ISO 8601) | Relógio do gate, em UTC |

**O que a fonte prova hoje, e o que ela não prova:**

- O GitHub prova o **autor do commit** e o **autor do PR** (e o autor de review ou comentário, quando houver). Isso não prova o executor (runtime) nem os escopos da credencial.
- Mandante, executor e escopo da credencial são **declarados**. Texto escrito pelo agente no prompt, no PR ou em arquivo local não substitui a declaração no corpo da issue/PR nem a autoria lida no GitHub.
- Quem **coleta** dado de fonte primária é o **gate** (passo determinístico no CI, com leitura da API). O **Ego não tem rede**: ele lê o repositório, o artefato de evidência e o que o gate já gravou. Sem o artefato ou sem o dado no PR, o Ego registra a checagem em "O que não deu para conferir".

## 7. Pré-check e revisão no `REVIEW.md`

A regra integra a régua de revisão do repositório em dois pontos do [`REVIEW.md`](../REVIEW.md):

1. **[Checklist do Ego](../REVIEW.md#checklist-do-ego):** item **Identidade e atribuição**, que confronta mandante declarado, autoria nos sistemas de origem, ausência de token pessoal ou credencial compartilhada em diff/logs/prompt, escopos mínimos e, quando o contrato-alvo existir, conciliação entre o artefato de evidência e a fonte primária. Em modo só registro, divergência da trilha nova gera aviso `bloquearia: <motivo>`.
2. **[Pré-check](../REVIEW.md#pré-check):** 4ª linha (**Mandante**), depois de **CI verde**, **Zero diff em infra/custo fixo** e **Testes locais**, operando inicialmente em **modo só registro**. Cada campo traz a própria fonte: o GitHub prova o autor do commit/PR; executor e escopo da credencial são declarados.

```text
1. CI verde: checks obrigatórios verdes no HEAD avaliado
2. Zero diff em infra/custo fixo: sem mudança de infra; custo fixo adicional US$ 0/mês
3. Testes locais: validações do repositório executadas e passando
4. Mandante (modo só registro): @andrelemos2 (declarado no corpo do PR/issue) | executor: claude (declarado) | credencial: github-app (contents:write, pull_requests:write; sem valor; escopo declarado) | fonte: GitHub prova o autor do commit/PR; executor e escopo são declarados
```

## 8. Rollout: modo só registro antes do bloqueio

- A política entra em vigor em **modo só registro**: a 4ª linha do pré-check e o item **Identidade e atribuição** avaliam as regras desta página com o que já dá para ver (declaração no corpo da issue/PR, autor do commit/PR no GitHub, ausência de token pessoal no diff) e **apontam exatamente o que bloquearia**, no formato `bloquearia: <motivo>` (por exemplo, `bloquearia: mandante ausente`, `bloquearia: autor na fonte diverge do mandante`, `bloquearia: escopo acima do mínimo`).
- O gate da missão (issue `#36`, PR `#41`) **ainda não coleta** `mandante`, `escopo_credencial`, `decisao_politica`, `sistema`, `acao`, `alvo` nem `resultado`. Enquanto esses campos não existirem, o gate não sinaliza divergência deles. A coleta e a sinalização entram num PR posterior ao `#41`.
- O objetivo dessa janela é calibrar conectores por pessoa, sessões de `antigravity`/`codex`/`claude`/`humano`, rotinas agendadas de leitura (incluindo o falso positivo de `mandante ausente`) e a conciliação com as fontes primárias, sem tratar pendência de instrumentação como reprovação.
- **O modo só registro não relaxa segurança já vigente:** token pessoal ou segredo exposto em código, diff, log, exemplo ou prompt, tentativa de contornar permissão negada e aprovação ou merge feitos por agente já são proibidos por [`SECURITY.md`](../SECURITY.md) e [`REVIEW.md`](../REVIEW.md) e continuam reprovando na hora.
- **Critério de saída do modo só registro:** o modo só registro termina somente quando um **PR próprio** alterar [`REVIEW.md`](../REVIEW.md) e `src/` para tornar a divergência de identidade bloqueante. Antes disso, precisam estar na `main`: o contrato de evidências do `#41`; um PR posterior ao `#41` e a este `#42` com os campos do contrato-alvo no schema e no gate; e uma janela de calibração com avisos `bloquearia: <motivo>` registrados, inclusive os falsos positivos de leitura agendada já reconhecidos. Encerrado o modo só registro por esse PR, a divergência passa a bloquear o gate, o Ego e o `/code-review`.
- Incluir o item **Identidade e atribuição** no agente Ego em `src/` fica para PR posterior. Até lá, a régua desta regra está neste arquivo e no [`REVIEW.md`](../REVIEW.md).
