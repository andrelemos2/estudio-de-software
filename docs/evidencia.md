# Contrato de evidências por missão (Evidence Gate)

Cada missão ou PR produz um artefato verificável em JSON (`evidencia-<mission_id>.json`), preso ao commit exato avaliado e resistente a quedas de conexão, retomadas e reexecuções.

O **Evidence Gate** ([`scripts/evidencia_gate.py`](../scripts/evidencia_gate.py)) é um passo determinístico em Python (apenas biblioteca padrão, Python 3.9+) executado no CI ([`.github/workflows/evidencia.yml`](../.github/workflows/evidencia.yml)), **não um agente**. Nenhum texto dentro de PR, comentário ou arquivo substitui as fontes primárias.

## Fluxo da missão

```text
Issue → Indy (quando precisar, antes do Neo) → Neo → revisores com veto + Ego lendo a evidência → André decide o merge
```

1. **Issue**: define o problema, o escopo, os critérios de aceite e declara os artefatos esperados na seção `## Artefatos esperados` (lista Markdown, parágrafo com caminhos em code spans, bloco de código com um caminho por linha, ou bloco JSON com `"artefatos_esperados"`). O identificador da execução combina o número da issue e a tentativa (`mission_id = "<issue>-t<tentativa>"`, por exemplo `36-t1`).
2. **Indy (quando precisar, antes do Neo)**: entra antes da implementação quando a mudança exige pesquisa de campo, benchmark, hipótese explícita ou desenho de estudo de efeito. Não tem poder de veto nem edita código.
3. **Neo**: executa a implementação usando as skills dos papéis tocados, registra operações sensíveis a retry no ledger write-ahead por `mission_id` e abre **PR Draft** com o pacote do [`REVIEW.md`](../REVIEW.md) (resumo do diff, custo fixo mensal e pré-check, inclusive a 4ª linha `Mandante` quando existir).
4. **Revisores com veto + Ego lendo a evidência**: os portões aplicáveis (`007`, `Smith`, `Murdock`, `Hunt`, `Atticus`, `Yoda`, `McClane`) e o `Ego` conferem o material real e a evidência ligada ao `HEAD` do PR. Se surgir novo commit depois do parecer, o parecer anterior perde validade.
5. **André decide o merge**: a aprovação final e o merge são sempre humanos (`type: User` no GitHub). Nenhum agente faz merge.

## Evidência técnica vs. aprovação humana

O schema completo do artefato gerado está em [`scripts/evidencia.schema.json`](../scripts/evidencia.schema.json). O gate separa a validação em duas dimensões independentes:

- **`evidencia_tecnica`** (`ok` / `falha`): registra se a evidência técnica está completa. Pendências transitórias (`check_obrigatorio_pendente`, `execucao_em_andamento` e `parecer_ego_pendente`) não entram em `evidencia_tecnica.motivos`: deixam `status = "PENDENTE_APROVACAO_HUMANA"` (quando a aprovação humana não está `"bloqueada"`) e aparecem em `motivos_reprovacao`. No CI, o gate espera os demais checks por `EVIDENCIA_ESPERA_S` segundos e também roda via `workflow_run` quando o workflow `"Validar plugin"` termina.
- **`aprovacao_humana`** (`estado` em `"aprovada"`, `"pendente"` ou `"bloqueada"`):
  - Sem revisão humana e sem merge (inclusive quando apenas bots aprovaram): `estado = "pendente"`, `status = "PENDENTE_APROVACAO_HUMANA"`.
  - Revisão humana com `CHANGES_REQUESTED` sem aprovação posterior: `estado = "bloqueada"`, `aprovada = false` e `status = "REPROVADA"`.
  - Merge realizado sem aprovação humana (`merge_sem_aprovacao_humana`): falha técnica grave (`evidencia_tecnica.ok = false`) e `estado = "bloqueada"`.
- **`aprovada`** (geral): só é `true` quando `evidencia_tecnica.ok == true`, **não há pendências técnicas** **e** `aprovacao_humana.estado == "aprovada"` (`status = "APROVADA"`).
- **Código de saída no CI**: o check só fica verde (`exit 0`) quando `aprovada == true`. Evidência pendente ou incompleta (`PENDENTE_APROVACAO_HUMANA`, inclusive aprovação humana ainda pendente) e evidência reprovada saem com código `!= 0`. O processo imprime `NAO_SUCESSO` com `status`, estados e `motivos`. As permissões do workflow continuam só de leitura; o não-sucesso aparece como falha do job, sem API de status com escrita.

| Regra | Fonte primária | Motivo de falha / estado quando não cumpre |
|---|---|---|
| Identificação da tentativa | CLI (`--mission-id`, `--executor`) | Erro de validação (`exit 2`) se `mission_id` fugir de `<issue>-t<tentativa>` ou se `executor` for vazio. Qualquer texto não vazio vale (`antigravity`, `codex`, `claude`, `humano` ou outro agente); o valor declarado não é reescrito para `humano`. |
| Consistência de commit | `github.head_sha` vs `ci.head_sha` | `sha_divergente`: execução de CI referente a outro commit não valida o `HEAD` atual. |
| Testes e checks do CI | `ci.run_id` e `ci.checks` | O próprio check `evidencia` (e runs do `Evidence Gate`) é ignorado; no modo `--github`, o gate aguarda os outros checks (`EVIDENCIA_ESPERA_S`) e o workflow também roda quando `"Validar plugin"` termina. Check obrigatório em andamento fica pendente (`check_obrigatorio_pendente`) e o check do CI sai em não-sucesso. Reprova com `ci_run_id_invalido`, `ci_sem_checks` ou `check_obrigatorio_falhando` quando check obrigatório concluído não termina em `success`. |
| Conclusão da execução (`exit_code`) | Conclusão do run de outro workflow no GitHub (`--github`) ou `execucao.exit_code` | Run de outro workflow ainda em andamento fica pendente (`execucao_em_andamento`). Run já concluído sem conclusão continua falha (`execucao_exit_code_ausente`, nunca inventa `0`), assim como `execucao_exit_code_invalido` ou `execucao_falhou` (`exit_code != 0`). No GitHub, `conclusion == "success"` gera `0` e qualquer outra conclusão gera valor diferente de `0`. |
| Artefatos esperados vs. produzidos | Issue da missão (`GET repos/{repo}/issues/{issue}`, registrada em `execucao.fonte_esperados`) vs arquivos do PR (`GET repos/{repo}/pulls/{pr}/files`) | Continua falha técnica: `artefatos_esperados_nao_declarados` se não houver declaração de autor confiável (não aprova por omissão), `execucao_sem_artefato` (execução sem artefato continua falha) ou `artefato_sha_divergente`. A issue vem do `mission_id` ou de verbos no corpo do PR (`Closes`, `Fixes`, `Ref`, `Fecha`, `Fechar`, `Resolve`, `Refere-se a`/`à`); o número do próprio PR nunca entra como fallback. Se a referência for um pull request, o gate falha. O corpo da issue só vale quando o `author_association` de quem a abriu é `OWNER`, `MEMBER` ou `COLLABORATOR`. Se não for, o corpo é ignorado e a seção `## Artefatos esperados` é buscada só em comentários da issue de autor confiável; vale o comentário confiável mais recente que tenha a seção. A fonte fica `issue#N` ou `issue#N/comentario#ID`. Sem fonte confiável, o gate reprova com `artefatos_esperados_nao_declarados`. No modo `--github`, `--fontes` não pode substituir os esperados nem o `exit_code`. |
| Avaliação independente (Ego) | `ego.veredito` e `ego.commit_avaliado` | Parecer do Ego ausente (`AUSENTE` ou vazio) fica pendente (`parecer_ego_pendente`) e o check do CI sai em não-sucesso. Reprova quando o Ego emite `REPROVADA` (`ego_reprovado`), quando o SHA está ausente (`ego_commit_ausente`) ou quando o parecer é de outro SHA (`ego_commit_divergente`). O SHA precisa estar presente e ser o `HEAD` do PR (aceita prefixo de 7+ hex). O parser lê `Commit avaliado: <SHA>` e o formato do Neo `no commit <SHA>`. Comentários e reviews só entram no parecer se `author_association` for `OWNER`, `MEMBER` ou `COLLABORATOR`. |
| Pacote de revisão (`REVIEW.md`) | `diff_resumo`, `custo_fixo_mensal_usd`, `precheck` | `diff_resumo_ausente`, `custo_fixo_ausente` (custo omitido não vira `0`), `custo_fixo_invalido` ou `precheck_ausente`. O pré-check é lido só do título da seção (`## Pré-check` e equivalentes), até o próximo título; menção solta da palavra no corpo não conta. Sem essa seção, o gate reprova com `precheck_ausente` e não sintetiza linhas do corpo. A seção guarda todas as linhas, inclusive a 4ª linha `Mandante`. |
| Aprovação humana | GitHub Reviews / Merge (`tipo_autor == "User"`) | `pendente` antes da revisão humana (check em não-sucesso); `bloqueada` em `CHANGES_REQUESTED`; `merge_sem_aprovacao_humana` (falha técnica) se houver merge sem humano. Campos `approved`/`aprovado` em arquivo e reviews de `Bot` são ignorados e listados em `campos_ignorados`. Reviews no modo `--github` também exigem `author_association` `OWNER`, `MEMBER` ou `COLLABORATOR`. |

## Retomada após queda e idempotência (Write-Ahead Ledger)

Para impedir operações duplicadas em quedas entre o efeito externo e o registro local, o gate mantém um ledger JSON atômico write-ahead por `mission_id` (`--ledger`):

1. **Write-ahead (`"intencao"`)**: `registrar_operacao(mission_id, chave, ledger_path=..., operacao=..., ja_ocorreu=...)` grava atomicamente a fase `"intencao"` no disco **antes** de invocar `operacao()`.
2. **Conclusão (`"concluida"`)**: somente depois que `operacao()` termina sem exceção a chave passa para `"concluida"` e devolve `"executada"`.
3. **Retomada segura**:
   - Se a chave já está `"concluida"`, devolve `"ja_registrada"` sem executar.
   - Se a chave ficou em `"intencao"` (o processo caiu ou lançou exceção antes de marcar `"concluida"`, possivelmente após o efeito externo acontecer), **não repete** a operação e devolve `"intencao_pendente"`.
   - Se um verificador `ja_ocorreu()` for fornecido na retomada: caso confirme que o efeito já ocorreu (`True`), marca `"concluida"` sem reexecutar e devolve `"ja_registrada"`; caso confirme que não ocorreu (`False`), executa e marca `"concluida"`.
4. **Nova tentativa**: uma nova tentativa deliberada usa novo identificador (`36-t2`), isolado de `36-t1` no mesmo ledger.

O ledger é opcional no CLI local (`--ledger`). O CI **não** depende de estado entre runs: cada execução recalcula a evidência nas fontes primárias do GitHub, sem restaurar artefato do run anterior e sem gravar ledger em `$RUNNER_TEMP`. Isso evita perda do arquivo efêmero do runner e dispensa `actions/download-artifact`, secret novo e custo extra (US$ 0/mês).

## Como rodar

### 1. Rodar a suíte de testes

```bash
python3 scripts/test_evidencia_gate.py -v
```

### 2. Avaliar offline a partir de um arquivo de fontes (`--fontes` e `--manifesto` opcional)

Exemplo de `fontes.json`:

```json
{
  "github": {
    "pr": 37,
    "head_sha": "ea45a0b9c8d7e6f5a4b3c2d1e0f9a8b7c6d5e4f3",
    "reviews": [
      { "autor": "andrelemos2", "tipo_autor": "User", "estado": "APPROVED" }
    ],
    "merge": { "feito": false, "por": null, "tipo_autor": null }
  },
  "ci": {
    "run_id": 987654321,
    "head_sha": "ea45a0b9c8d7e6f5a4b3c2d1e0f9a8b7c6d5e4f3",
    "checks": [
      { "nome": "validate", "conclusao": "success", "obrigatorio": true }
    ]
  },
  "ego": {
    "veredito": "APROVADA",
    "commit_avaliado": "ea45a0b9c8d7e6f5a4b3c2d1e0f9a8b7c6d5e4f3"
  },
  "execucao": {
    "exit_code": 0,
    "artefatos_esperados": [
      { "nome": "scripts/evidencia_gate.py", "sha": "1111aaaa" }
    ],
    "artefatos_produzidos": [
      { "nome": "scripts/evidencia_gate.py", "sha": "1111aaaa" }
    ]
  },
  "diff_resumo": "+620 -0 em 6 arquivos",
  "custo_fixo_mensal_usd": 0,
  "precheck": [
    "Escopo: contrato determinístico de evidências por missão (#36).",
    "Risco: nível 3 por adicionar workflow em .github/workflows/evidencia.yml.",
    "Operação: stdlib Python 3.9+, somente leitura no GitHub, custo fixo US$ 0/mês."
  ]
}
```

Comando (opcionalmente passando `--manifesto issue-36.md` apenas em modo offline/local):

```bash
python3 scripts/evidencia_gate.py \
  --mission-id 36-t1 \
  --executor antigravity \
  --fontes fontes.json \
  --ledger /tmp/ledger-36.json \
  --saida evidencia-36-t1.json
```

### 3. Ler diretamente de um PR e da Issue no GitHub (`--github`, somente leitura)

A issue da missão (extraída de `--mission-id`, ex.: `36-t1` lê a issue `#36`) deve declarar os artefatos esperados numa seção Markdown `## Artefatos esperados` (lista, parágrafo com caminhos em code spans ou bloco de código) ou bloco JSON com `"artefatos_esperados"`. O corpo da issue só é lido quando quem a abriu tem `author_association` `OWNER`, `MEMBER` ou `COLLABORATOR`. Se a issue foi aberta por outro autor, o corpo é ignorado e a mesma seção precisa estar no comentário confiável mais recente da issue. A evidência registra a fonte em `execucao.fonte_esperados` como `issue#N` ou `issue#N/comentario#ID`. No CI, a issue também pode ser resolvida por `Fecha #36`, `Fechar #36`, `Resolve #36`, `Refere-se à #36` ou `Refere-se a #36`. A referência precisa ser uma issue de verdade: se o número for o do próprio PR, o gate falha.

```markdown
## Artefatos esperados
- `scripts/evidencia_gate.py`
- `scripts/evidencia.schema.json`
- `scripts/test_evidencia_gate.py`
```

A mesma seção também aceita declaração fora de lista, por exemplo um parágrafo com caminhos em code spans (`scripts/evidencia_gate.py`) ou um bloco de código com um caminho por linha (`docs/evidencia.md`).

O gate usa apenas chamadas `gh api --method GET` com permissões mínimas de leitura (`contents: read`, `issues: read`, `pull-requests: read`, `checks: read`, `actions: read`):

```bash
python3 scripts/evidencia_gate.py \
  --mission-id 36-t1 \
  --executor antigravity \
  --github 37 \
  --repo andrelemos2/estudio-de-software
```

### 4. Registrar operação write-ahead via CLI (`--fase intencao|concluida`)

```bash
python3 scripts/evidencia_gate.py registrar \
  --mission-id 36-t1 \
  --chave abrir-pr-draft \
  --fase intencao \
  --ledger /tmp/ledger-36.json

# ... executa a operação externa se a saída foi "intencao" ...

python3 scripts/evidencia_gate.py registrar \
  --mission-id 36-t1 \
  --chave abrir-pr-draft \
  --fase concluida \
  --ledger /tmp/ledger-36.json
```
