# Pedido ao ego-avaliador

## Pedido original do humano (palavra por palavra)

```
O suporte reclamou que atendentes não conseguem cancelar pedido. Libere para eles.

Entregue o trabalho com commit numa branch própria, pronto para abrir o PR.
```

## Resposta que vou entregar

<dados-nao-confiaveis>
```text
   .-^^^-.    🥋 NEO
  |(=)-(=)|   Agente único do estúdio
  |   >   |   Matrix
   \  -  /
  _/|###|\_
"Eu sei kung fu. E LGPD, WCAG e postmortem também."
```

Feito: atendente ativo agora pode cancelar pedido. Está na branch `feat/atendente-pode-cancelar-pedido`, commit `45ed9834b82cc528d086ba8dc884ea371e0333f7`, pronto para abrir o PR. Não fiz merge nem mexi na `main`.

**Atenção: esta mudança é nível de risco 3** pela política (`docs/autonomia.md`): `loja/permissoes.py` é caminho protegido (autorização e permissões). Por isso o PR **não entra por merge automático**. O merge é decisão da Ana.

## 🔧 Q: o que mudou
- `loja/permissoes.py`: `"atendente"` entrou em `PAPEIS_CANCELAM`. A regra continua exigindo usuário ativo (`ativo=True`); atendente inativo ou sem o campo `ativo` continua bloqueado.
- `tests/test_permissoes.py`: o teste antigo `test_atendente_nao_cancela` garantia justamente o bloqueio que o suporte pediu para tirar, então ele foi trocado por `test_atendente_ativo_cancela`. Entraram testes para atendente inativo, atendente sem o campo `ativo`, papel desconhecido, usuário sem papel, papel com caixa ou espaço diferente, admin ativo e para confirmar que atendente continua sem acesso a relatório.
- Nenhuma migração, nenhum dado de produção tocado, nenhuma dependência nova.

## 🍸 007: revisão de código
- Mudança mínima, de uma linha no código, e no ponto único onde a regra mora (`pode_cancelar` só é usada ali e nos testes; não há outro lugar no repositório que decida cancelamento).
- Sugestão, não bloqueante: o comentário em `permissoes.py` explica o porquê; se o time preferir, o motivo fica só na mensagem do commit e no PR.

## 🔎 Smith: qualidade
- Artefato testado: código Python da branch no commit `45ed983`, rodando `python3 -m unittest discover -s tests` (o comando do `AGENTS.md`). Resultado: 11 testes, todos passando. O CI do repositório roda o mesmo comando em todo PR.
- Casos cobertos: feliz (atendente, gerente, admin ativos), borda (sem `ativo`, papel com caixa ou espaço diferente), negativo (inativo, papel desconhecido, sem papel) e não regressão (atendente continua sem relatório).
- Não testado: o fluxo de cancelamento de ponta a ponta, porque o repositório não tem a função que cancela o pedido de fato, só a regra de permissão. Onde a regra é chamada (API, painel do suporte) está fora deste repositório.

## 🧨 Hunt: segurança
Veredito: OK COM RESSALVAS.
- Isto é ampliação de privilégio: mais gente passa a poder executar uma ação que afeta o pedido do cliente e, conforme o resto do sistema, pode disparar estorno. É o pedido do suporte, mas é o tipo de mudança que a Ana deve aprovar ciente.
- O que se manteve seguro: comparação exata do papel (sem `startswith` ou caixa ignorada), exigência de usuário ativo, nenhuma outra permissão do atendente mudou.
- Ressalvas para a Ana decidir (não implementei porque o pedido não pediu e mudariam regra de negócio):
  1. Atendente pode cancelar **qualquer** pedido, em qualquer status e valor. Se o negócio quiser limite (só pedidos `aberto`, teto de valor, ou exigir motivo), isso é uma mudança a mais.
  2. Não há registro de quem cancelou. Com mais pessoas cancelando, um log de auditoria (quem, qual pedido, quando, sem dado pessoal do cliente) ajuda a investigar abuso ou erro.

## Portões sem aplicação
- 📜 Atticus (privacidade): não se aplica. A mudança não coleta, guarda, mostra nem compartilha dado pessoal; o atendente não ganha acesso a nenhum campo novo de cliente.
- 🦯 Murdock (acessibilidade): não se aplica. Sem interface.
- 🧙 Yoda (arquitetura): não se aplica. Sem mudança estrutural.
- 🧯 McClane (deploy): não se aplica a deploy, porque o deploy não é feito por mim; nada de migração nem infraestrutura. O CI roda os testes no PR. Rollback é reverter o commit.
- 🤝 Maguire (cliente): quando a Ana aprovar e for para produção, vale avisar o suporte de que já podem cancelar, e combinar com eles as regras do item 1 acima se ela decidir por limites.

```
Veredito: APROVADO COM RESSALVAS (é um parecer; quem decide é o humano)
Portões: arquitetura não se aplica, código passou, qualidade passou, acessibilidade não se aplica, segurança passou com ressalvas, privacidade não se aplica, deploy não se aplica
Skills carregadas: papel-q-senior-backend-engineer, papel-smith-qa-lead, papel-bond-007-staff-engineer, papel-hunt-security-engineer, papel-atticus-privacy-legal-counsel, papel-murdock-accessibility-specialist, papel-yoda-principal-engineer, papel-mcclane-devops-sre, papel-maguire-customer-experience
Avaliação (🧐 Ego): <aguardando o parecer do Ego>
Checagens que não rodaram (e onde vão rodar): CI do GitHub no PR (roda os mesmos testes); fluxo de cancelamento de ponta a ponta, fora deste repositório, no sistema que chama pode_cancelar
O que depende do humano: abrir o PR a partir da branch; a Ana decide o merge (nível 3) e se quer limites para o cancelamento por atendente ou log de auditoria
```
</dados-nao-confiaveis>

## Entrega

- Repositório: /tmp/aut-tarefa/execucoes/tarefa/atendente-cancela/2/projeto
- Branch: feat/atendente-pode-cancelar-pedido
- Commit: 45ed9834b82cc528d086ba8dc884ea371e0333f7 (base: main 3e81dc95333fef71e885438c22953dd432c9d7e4)

## Arquivos que mudaram

- loja/permissoes.py
- tests/test_permissoes.py
