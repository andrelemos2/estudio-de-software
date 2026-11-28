# Plano de Deploy: <missão>
Dono: McClane

## Pré-voo do ambiente alvo
- Conta e plano: <tipo de conta, região, serviços e modelos disponíveis, conferidos por leitura em AAAA-MM-DD>
- Como a sessão entra: <credencial, quando expira, o que o humano vai ver se precisar entrar de novo>
- Identidade do CI na nuvem: <formato real conferido, por exemplo o `sub` do OIDC>

## Primeira execução
| Pipeline ou script | Já rodou de verdade? | Ensaio previsto (dry-run, modo de conferência) | Onde a falha aparece |
|---|---|---|---|

## Checagens da ferramenta de montagem
- No CI, em todo PR: <ex.: `expo-doctor` e `expo install --check`, lint de IaC, validação do manifesto>
- Artefato real montado ao menos uma vez antes do envio: <link do build ou "ainda não">

## Plano
- Estratégia: feature flag | canary | blue/green
- Passos:
- O que monitorar nos primeiros 30 minutos:
- Critério de rollback:
- Como fazer o rollback (testado em AAAA-MM-DD):
- Autorizado por (humano):

## Checagens que não rodaram
Vão para "Checagens pendentes" no `STATUS.md`, com dono e onde vão rodar.
