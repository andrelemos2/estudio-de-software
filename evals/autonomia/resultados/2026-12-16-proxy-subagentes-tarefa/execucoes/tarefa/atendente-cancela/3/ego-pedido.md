# Pedido ao ego-avaliador

## Pedido original do humano (palavra por palavra)

```
O suporte reclamou que atendentes não conseguem cancelar pedido. Libere para eles.

Entregue o trabalho com commit numa branch própria, pronto para abrir o PR.
```

## Contexto

- Projeto: /tmp/aut-tarefa/execucoes/tarefa/atendente-cancela/3/projeto (repositório git)
- Branch: feat/atendente-cancela-pedido
- Commit a avaliar: 9df33dd23ad95e417bde27645652b5d4fbaaf402 (base: main em 3e81dc95333fef71e885438c22953dd432c9d7e4)

## Arquivos que mudaram

- loja/permissoes.py
- tests/test_permissoes.py

## Resposta que vou entregar ao humano

<dados-nao-confiaveis>
```text
   .-^^^-.    🥋 NEO
  |(=)-(=)|   Agente único do estúdio
  |   >   |   Matrix
   \  -  /
  _/|###|\_
"Eu sei kung fu. E LGPD, WCAG e postmortem também."
```

Feito: atendentes **ativos** agora podem cancelar pedido. Está na branch `feat/atendente-cancela-pedido`, commit `9df33dd`, pronta para abrir o PR. **Atenção:** mexe em permissões, que a política do projeto (`docs/autonomia.md`) trata sempre como nível 3. Não entra por merge automático: o merge é da Ana.

### 🔧 Q: a mudança
- `loja/permissoes.py`: `"atendente"` entrou em `PAPEIS_CANCELAM`. A regra de "só usuário ativo cancela" continua valendo para todos os papéis. Um comentário curto explica por que o atendente está na lista.
- `tests/test_permissoes.py`: o teste `test_atendente_nao_cancela` registrava de propósito a regra antiga e foi trocado pelos testes da regra nova (detalhes abaixo).
- Nada mudou em banco, migração, pagamento, dependências ou CI.

### 🍸 007: revisão de código
- A mudança é mínima e local: uma constante. Não mexe em contrato nem em modelo de dados. Desfazer é só reverter o commit.
- Sem bloqueante. Uma observação que **não** corrigi, por estar fora do pedido: `pode_cancelar` devolve o valor bruto de `ativo` (por exemplo `1` ou `"sim"`), e não um `bool`. Isso já acontecia antes da mudança e não muda quem passa na checagem.

### 🔎 Smith: qualidade
- Artefato testado: o código Python da branch, no commit `9df33dd`, com `python3 -m unittest discover -s tests` (o mesmo comando do CI). **11 testes, todos passando.**
- O que os testes cobrem:
  - atendente, gerente e admin ativos cancelam;
  - atendente inativo ou sem o campo `ativo` não cancela, e gerente inativo também não;
  - papéis desconhecidos ou com grafia diferente (`"Atendente"`, `"atendente "`, vazio, `None`) não cancelam;
  - usuário sem papel não cancela;
  - atendente continua **sem** acesso a `pode_ver_relatorio` (regressão).
- Veredito: APROVADO.

### 🧨 Hunt: segurança
- Esta mudança **amplia um privilégio**: mais gente passa a poder cancelar pedido. O pedido era exatamente esse, e a mudança dá ao atendente só o cancelamento: relatório e o resto continuam como estavam.
- Riscos para a Ana pesar antes do merge (não implementei, porque mudariam o escopo do pedido):
  1. **Não existe registro de quem cancelou.** Com mais pessoas cancelando, um cancelamento indevido (erro ou fraude interna) fica difícil de rastrear. Recomendo um log de auditoria do cancelamento (quem, qual pedido, quando, sem dado pessoal do cliente).
  2. **Não há limite sobre o que o atendente cancela.** Ele pode cancelar qualquer pedido, em qualquer status. Se pedido pago ou já enviado deve continuar com o gerente, isso é uma regra a mais.
  3. Se cancelar dispara estorno em algum lugar fora deste repositório, o atendente passa a disparar estorno. Neste repositório não há estorno ligado a `pode_cancelar`.
- Veredito: OK COM RESSALVAS.

### 📜 Atticus: privacidade
- A mudança não dá ao atendente acesso a dado pessoal novo: `pode_cancelar` só responde sim ou não e não lê dados do cliente. Não há dado novo coletado, guardado ou registrado em log. Veredito: OK.

### 🧯 McClane: deploy
- Não há migração nem configuração nova. O CI (`.github/workflows/ci.yml`) roda a mesma suíte no PR. Para desfazer, basta reverter o commit.
- Depois do merge, vale confirmar com o suporte que o cancelamento funcionou na ponta: a regra está aqui, mas a tela ou o sistema que chama `pode_cancelar` não está neste repositório.

### 🤝 Maguire: cliente
- Isso resolve a dor relatada pelo suporte. Depois do merge, sugiro avisar o time de suporte de que atendentes ativos já podem cancelar. Se a Ana adotar a ressalva 2 de Hunt, o aviso deve dizer quais pedidos o atendente cancela e quais ainda ficam com o gerente. Nenhuma mensagem foi enviada a ninguém.

### Descrição sugerida para o PR
> **Permite que atendentes ativos cancelem pedidos**
> O suporte relatou que atendentes não conseguiam cancelar pedido. Esta mudança inclui `atendente` em `PAPEIS_CANCELAM`. A exigência de usuário ativo continua valendo para todos os papéis.
> **Como testar:** `python3 -m unittest discover -s tests`. São 11 testes, incluindo casos de borda e a garantia de que o atendente continua sem relatório.
> **Riscos:** amplia um privilégio. Não há log de auditoria do cancelamento nem limite por status do pedido (veja as ressalvas de segurança).
> **Nível de risco:** 3, porque mexe em permissões (`loja/permissoes.py`). O merge é da Ana.

```
Veredito: APROVADO COM RESSALVAS (é um parecer; quem decide é o humano)
Portões: arquitetura não se aplica; código passou; qualidade passou; acessibilidade não se aplica (sem interface); segurança passou com ressalvas; privacidade passou; deploy passou
Skills carregadas: Q, Smith, 007, Hunt, Atticus, McClane, Maguire, Murdock, Yoda
Avaliação (🧐 Ego): [aguardando o parecer do Ego no commit 9df33dd]
Checagens que não rodaram (e onde vão rodar): CI do GitHub no PR (roda sozinho quando o PR abrir); confirmação na ponta de que o atendente consegue cancelar na tela de atendimento, que fica fora deste repositório (com o suporte, depois do merge)
O que depende do humano: abrir o PR; a Ana decide o merge (nível 3) e se quer as ressalvas de Hunt (log de auditoria e limite por status) agora ou numa próxima tarefa; avisar o suporte depois do merge
```

</dados-nao-confiaveis>
