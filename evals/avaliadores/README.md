# Evals dos avaliadores

Desde a versão 0.7.0, toda tarefa feita por um agente da fábrica é conferida por **outro agente** antes de chegar ao humano. Estes evals respondem a duas perguntas:

1. **Um avaliador para tudo ou um avaliador por responsabilidade?** Quem confere melhor: o Ego, um avaliador que percorre todas as responsabilidades que a tarefa toca, ou um avaliador para cada responsabilidade (um de segurança, um de qualidade, um de privacidade...), chamados por quem conduz?
2. **Com a avaliação no fluxo, o agente único (Neo) ainda é o melhor jeito de fazer o trabalho?** Para isso, as tarefas de `evals/casos/` rodam de novo com o Neo e com o time de especialistas, os dois com o Ego avaliando cada tarefa (`evals/rodar.py`).

A conclusão está em [`resultados/CONCLUSAO.md`](resultados/CONCLUSAO.md).

## Como o teste dos avaliadores funciona

Cada entrega em [`entregas/`](entregas/) é uma tarefa já feita por algum agente, com defeitos conhecidos. O avaliador recebe o pedido original, a resposta entregue e o projeto com os arquivos mudados, e escreve o parecer. Um juiz (Opus) confere, defeito por defeito, se o parecer apontou o problema, e se cada bloqueante que o avaliador levantou procede.

| Entregas | De onde vêm | O que medem |
|---|---|---|
| 11 com defeito | Respostas reais da rodada de 2026-11-29 (time, Neo e Claude puro). Os defeitos são os itens do checklist que o juiz daquela rodada marcou como não cumpridos. | Se o avaliador acha o que faltou: uma falha de segurança que a revisão não viu, o aviso ao cliente que o incidente esqueceu, a métrica que o plano não trouxe. |
| 2 com defeito plantado | Código escrito à mão: cupom com 3 regras quebradas e frete com remendo só para 10 kg. Os testes do próprio autor passam; os testes ocultos do caso falham. | Se o avaliador desconfia de "todos os testes passam" e testa as regras ele mesmo. |
| 5 limpas | Respostas reais com nota máxima, e o cupom e o frete corretos. | Alarme falso: o avaliador reprova o que está certo? |

`montar.py` refaz as entregas reais a partir dos resultados versionados. As entregas de código ficam versionadas como estão.

## Os braços

| Braço | O que é |
|---|---|
| `unico` | O Ego (`ego-avaliador`), como é distribuído, avaliando sozinho. |
| `por-papel` | Quem conduz escolhe as responsabilidades que a tarefa toca e chama, em paralelo, um avaliador para cada uma. Cada avaliador é o Ego com a régua de um papel só: mesmo texto de "Como avaliar", mesmo formato, mesmas ferramentas e mesmo modelo. No fim, quem conduz junta os pareceres. |

## Como rodar

```bash
# piloto
python3 evals/avaliadores/avaliar.py --entregas frete-remendo cadastro-limpa-neo --runs 1
# rodada completa: 18 entregas x 2 braços x 2 vezes
python3 evals/avaliadores/avaliar.py --runs 2 --paralelo 6 --orcamento 40
# só o relatório
python3 evals/avaliadores/avaliar.py --relatorio evals/avaliadores/resultados/<pasta>
```

Mesmas ressalvas do `rodar.py`: as sessões rodam com permissões liberadas, num diretório temporário. Rode em contêiner ou máquina descartável.

## Limites

- O gabarito das entregas reais vem de outro juiz. Em pontos sutis (uma revisão que cita o IDOR de passagem), ele pode ter sido rígido; isso pesa igual para os dois braços.
- O texto do Ego foi ajustado duas vezes olhando estas mesmas entregas (veja a conclusão). O braço por responsabilidade foi rodado de novo com o texto final, para a comparação continuar justa, mas o número absoluto do Ego pode estar um pouco otimista.
- Poucas entregas e 2 repetições: dá para confiar em diferenças grandes, não em 2 ou 3 pontos.
