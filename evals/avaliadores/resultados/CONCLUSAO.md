# Cada tarefa avaliada por outro agente: um avaliador ou um por responsabilidade?

Rodadas de 2026-11-29 e 2026-11-30. Custo total destes testes: cerca de US$ 95, preço de tabela, contando as rodadas de ajuste.

## Resposta curta

**Toda tarefa da fábrica agora passa por outro agente, o Ego, antes de chegar ao humano. Um avaliador só, que percorre cada responsabilidade que a tarefa toca, foi a melhor escolha.** Um avaliador por responsabilidade achou um pouco mais de defeitos, mas reprovou quase metade das entregas que estavam certas, e mais da metade dos bloqueantes que ele levantou não procediam. Custou seis vezes mais e levou três vezes e meia o tempo.

| Avaliadores com Sonnet 5.5, 18 entregas, 2 vezes cada | Um avaliador (Ego) | Um por responsabilidade |
|---|---|---|
| Defeitos conhecidos apontados | 74% | **80%** |
| Entregas com defeito reprovadas | 23 de 26 | **26 de 26** |
| Entregas certas reprovadas (alarme falso) | **1 de 10** | 4 de 10 |
| Bloqueantes que não procediam | **25 de 79 (32%)** | 177 de 300 (59%) |
| Código com bug plantado reprovado | 4 de 4 | 4 de 4 |
| Custo por avaliação | **US$ 0,07** | US$ 0,43 |
| Tempo por avaliação | **26 s** | 93 s |

Detalhe por entrega: [relatório](2026-11-30-sonnet/RELATORIO.md).

## Por que um avaliador só

O avaliador por responsabilidade é mais desconfiado, e isso tem dois lados. Ele reprovou todas as entregas com defeito, mas também reprovou 4 das 10 que estavam certas. Cada avaliador olha só o seu papel e cobra tudo o que o papel dele cobraria, mesmo o que a tarefa não pede: numa revisão de PR certa, o de QA reprovou dizendo que faltava um plano de testes, e o de deploy cobrou um plano de rollback de um PR que nem ia entrar. E, ao juntar os pareceres, quem conduz às vezes listou os problemas do PR revisado como se fossem defeitos da revisão. Quem conduz junta os pareceres e, pela regra, reprova se qualquer um reprovou. Na prática, quase tudo volta para correção, e quem corrige perde tempo com cobranças que não procedem. Uma avaliação que reprova quase tudo deixa de informar.

O Ego vê a tarefa inteira e sabe o que ela pede. Por isso consegue separar o que falta do que seria bom ter.

## O que precisou mudar no Ego

A primeira versão do Ego era branda demais. Achava 57% dos defeitos e reprovou só 5 das 26 entregas com defeito: concordava com a conclusão da entrega e tratava o que faltava como ressalva. Duas mudanças resolveram:

1. **Ler o material antes da entrega.** Ele anota o que uma boa entrega precisa ter (os problemas do PR, a causa do incidente) antes de ler o que o agente fez, para não ser puxado pela conclusão dele.
2. **Percorrer cada responsabilidade com uma tabela, e na dúvida o papel se aplica.** Ele achava, por exemplo, que comunicação com o cliente "não se aplica" a um incidente, o mesmo erro que o time de especialistas cometia na rodada anterior. Agora, o que fica como "falta" na tabela é bloqueante.

Com isso, os defeitos apontados foram de 57% para 74% e as entregas com defeito reprovadas, de 5 para 23 de 26. O alarme falso ficou em 1 de 10.

**Ressalva honesta:** o texto do Ego foi ajustado olhando estas mesmas entregas, então o número dele pode estar um pouco otimista. O braço por responsabilidade foi rodado de novo com o texto final (os avaliadores por papel usam o mesmo "Como avaliar"), para a comparação continuar justa. As tarefas de ponta a ponta abaixo não foram usadas no ajuste.

## Com a avaliação no fluxo, o Neo ainda é o melhor jeito de fazer o trabalho?

Sim. A avaliação por outro agente muda quem confere, não quem faz. Rodei as 6 tarefas dos evals com o Neo e com o time de especialistas, os dois com o Ego avaliando cada tarefa, e rodei de novo o time da v0.6.0 (sem Ego) para conferir a decisão anterior com o ambiente de teste corrigido (veja "Um problema no ambiente de teste").

| Nota (0 a 1), custo e tempo por tarefa | Haiku 5.5 | Sonnet 5.5 |
|---|---|---|
| Neo, v0.6.0 (sem avaliação por outro agente) | 0,96 · US$ 0,01 · 0,9 min | 0,99 · US$ 0,10 · 0,7 min |
| **Neo + Ego (v0.7.0)** | **0,98** · US$ 0,05 · 4,8 min | **0,99** · US$ 0,29 · 1,3 min |
| Time de especialistas, v0.6.0, rodado de novo | 0,91 · US$ 0,02 · 0,9 min | 0,93 · US$ 0,34 · 1,1 min |
| Time de especialistas + Ego | 0,88 · US$ 0,03 · 2,3 min | não rodado |

- **O Neo chamou o Ego em todas as tarefas** (18 de 18 com Haiku, 12 de 12 com Sonnet), sem ninguém pedir. Quem conduz o time chamou em só 11 de 18: com várias etapas, a avaliação é mais um passo que se esquece.
- **Com Haiku, o Ego subiu a nota do Neo** de 0,96 para 0,98. No plano de exportar CSV, todas as execuções passaram a trazer métricas, critérios de aceite e CSV injection. Com Sonnet, o Neo já estava em 0,99 e continuou.
- **O time continuou atrás** com e sem Ego. A causa é a mesma da rodada anterior: quem conduz deixa papéis de fora e perde detalhe ao juntar as respostas. O Ego pega parte disso, mas quando reprova duas vezes, o time às vezes devolve só a correção, e não a resposta inteira.
- **O custo do Ego:** com Sonnet, a tarefa do Neo passou de US$ 0,10 para US$ 0,29 e de 0,7 para 1,3 minuto. Ainda fica abaixo do time de especialistas sem avaliação (US$ 0,34).

## Recomendação

1. **Manter o Neo como quem faz o trabalho, e o Ego como quem confere cada tarefa.** É a ideia inicial: cada tarefa de qualquer agente avaliada por outro. A decisão da v0.6.0 respondia outra pergunta (quem faz o trabalho) e deixava o Neo conferir a si mesmo. Esse era o buraco, e o Ego fecha.
2. **Um avaliador para tudo, não um por responsabilidade**, pelos números acima.
3. **Para mudança de alto risco** (pagamento, dado sensível, produção), além do Ego, continua valendo pedir a segunda opinião de um especialista que só lê (Hunt, Smith, Murdock, Atticus). Ali, um olhar desconfiado por área vale o custo e o alarme falso.
4. **Próximo passo, se o custo pesar:** testar o Ego num modelo menor que o do Neo. Ele roda no mesmo modelo da sessão (`model: inherit`); não foi testado com outro.

## Um problema no ambiente de teste

No meio da rodada, achei uma variável de ambiente (`CLAUDE_AUTO_BACKGROUND_TASKS`) que a sessão de onde os evals rodam passava para as sessões testadas. Com ela, os subagentes iam para segundo plano e a resposta final às vezes virava só um complemento ("o plano completo está na resposta anterior"), com nota baixa por um motivo que não é da fábrica. Agora `rodar.py` e `avaliar.py` limpam essa variável. Todas as rodadas desta conclusão foram feitas sem ela.

Como a rodada da v0.6.0 também pode ter sido afetada, rodei de novo o time de especialistas daquela versão: deu 0,93 com Sonnet e 0,91 com Haiku, contra 0,94 e 0,89 na rodada original. A conclusão anterior se mantém. Também deixei o Neo e o método dizendo explicitamente para esperar o parecer do Ego e responder uma vez só, com a resposta completa.

## Até onde vale

- 18 entregas e 2 repetições nos avaliadores; 6 tarefas e 2 ou 3 repetições de ponta a ponta. Dá para confiar em diferenças grandes (alarme falso de 1 contra 4 em 10, custo seis vezes maior), não em 2 ou 3 pontos.
- O gabarito das entregas reais vem do juiz da rodada anterior e pode ser rígido em pontos sutis. Pesa igual para os dois braços.
- As tarefas cabem numa conversa. Missões longas não foram testadas.
