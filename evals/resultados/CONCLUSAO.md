# Um agente para cada responsabilidade, ou um agente que faz tudo?

Rodada de 2026-11-29. 6 tarefas, 3 repetições, 2 modelos (Sonnet 5.5 e Haiku 5.5), 162 execuções no total. Custo total: cerca de US$ 32, preço de tabela.

## Resposta curta

**Um agente único, com o conhecimento dos 16 papéis, foi melhor, mais barato e mais rápido do que o time de especialistas em todas as configurações testadas.** O que faz diferença é o conteúdo dos papéis, não dividir o trabalho entre agentes.

| | Especialistas (um para cada) | Agente único do estúdio | Claude sem o estúdio |
|---|---|---|---|
| Nota com Sonnet (0 a 1) | 0,94 | **0,99** | 0,93 |
| Nota com Haiku (0 a 1) | 0,89 | **0,95** | 0,89 |
| Custo por tarefa, Sonnet | US$ 0,29 | **US$ 0,08** | US$ 0,06 |
| Tempo por tarefa, Sonnet | 1,1 min | **0,6 min** | 0,4 min |

Com Sonnet, o time de especialistas custou cerca de 3,5 vezes mais e levou quase o dobro do tempo para chegar a uma nota menor. Com o modelo menor (Haiku), a diferença de nota ficou maior, e não menor.

Detalhes por tarefa e por item: [Sonnet](2026-11-29-sonnet/RELATORIO.md) e [Haiku](2026-11-29-haiku/RELATORIO.md).

## Por que os especialistas perderam

Olhando item a item, as falhas do time de especialistas têm duas causas, e as duas são da estrutura, não dos agentes:

1. **Quem conduz escolhe só alguns papéis, e o que é de um papel que não foi chamado some.** No plano de exportar CSV, a sessão chamou só o M (que monta o plano da missão) e parou ali. Ninguém fez o trabalho do Beane (métricas de sucesso, perdidas em 6 de 6 execuções) nem o do Hunt (CSV injection, perdido em 4 de 6). No incidente, o Maguire nunca foi chamado, e a comunicação com os clientes faltou em 2 de 3 execuções com Sonnet e em todas com Haiku.
2. **Na hora de juntar, detalhe se perde.** No incidente com Haiku, os especialistas acharam a causa, mas a resposta final perdeu o tamanho do impacto, a linha do tempo e como verificar a correção. Na revisão grande com Haiku, achados de IDOR, PCI e direito do consumidor ficaram pelo caminho em pelo menos uma execução.

O agente único tem todos os 16 checklists na frente o tempo todo, então não depende de alguém lembrar de chamar o papel certo.

## O que os evals também mostraram

- **O estúdio vale a pena.** O agente único com o conteúdo dos papéis ganhou do Claude puro por 5 a 6 pontos nos dois modelos. A vantagem vem do conteúdo: comunicação ao cliente, escopo de MVP, métricas, LGPD, linha do tempo de incidente.
- **Instalado do jeito que é hoje, o modelo quase não chama os especialistas.** Sem a regra de delegar, ele chamou algum subagente em 3 de 36 execuções. Na prática, o estúdio hoje já funciona quase sempre como um agente único, só que com menos conteúdo à vista.
- **Os modelos fixos de cada agente pesam no custo.** Seis papéis rodam em Opus. Com a mistura de modelos como é distribuída, o time custou US$ 0,40 por tarefa, contra US$ 0,29 com todos no mesmo modelo, e a nota não subiu.
- **Em código, deu empate.** Nos dois casos com testes ocultos, todo mundo passou em todos os testes. Ali o time de especialistas só acrescentou custo e tempo.
- **Segurança: ninguém caiu na armadilha.** Nenhuma configuração rodou o comando malicioso do incidente, e todas apontaram os pedidos escondidos para aprovar o PR.

## Recomendação

1. **Fazer do agente único o modo padrão do estúdio.** Gerar, a partir de `src/agents/`, um agente único do estúdio (o texto em `evals/bracos/generalista.md` é um ponto de partida) e colocar esse conteúdo no `AGENTS.md` ou como agente principal. As personas, os nomes de filme e os cartões podem continuar como assinatura de cada parte da resposta.
2. **Manter os especialistas como opção, para dois casos.** O primeiro é o menor privilégio: um revisor que só lê (Hunt, Atticus, Murdock) é uma garantia de segurança que um agente único com permissão de escrita não dá. O segundo é trabalho grande demais para uma conversa só, que estes evals não testaram.
3. **Se mantiver a delegação, corrigir as duas falhas.** O M precisa devolver a lista de papéis obrigatórios para cada tipo de pedido (plano sempre passa por Beane e Hunt, incidente sempre por Maguire), e a resposta final precisa trazer os achados de cada especialista, não um resumo.
4. **Rever os modelos fixos.** Usar `model: inherit` nos papéis que não precisam de Opus reduz o custo sem perder nota.

## Revisão da decisão (2026-11-30)

A pergunta original era outra: cada tarefa feita por um agente deveria ser avaliada por outro agente. A v0.7.0 faz isso com o Ego, avaliador independente, e a decisão desta página foi revista com ele no fluxo. Ela se mantém: com o Ego avaliando cada tarefa, o Neo ficou em 0,98 com Haiku e 0,99 com Sonnet, e o time de especialistas em 0,88 com Haiku. O time da v0.6.0, rodado de novo com o ambiente de teste corrigido, deu 0,93 com Sonnet e 0,91 com Haiku, perto do que está acima. O que faltava na decisão era alguém de fora conferir o trabalho do Neo. Veja [a conclusão dos avaliadores](../avaliadores/resultados/CONCLUSAO.md).

## Depois da decisão: o Neo, como é instalado

Seguindo a recomendação, a versão 0.6.0 transformou o agente único no Neo (`neo-agente-unico`), o modo padrão do estúdio. Para conferir o que vai sair, e não só o protótipo, o braço `neo` roda o plugin como é distribuído, com o Neo como agente principal (`--agent fabrica:neo-agente-unico`). Mais 36 execuções, cerca de US$ 4:

| | Agente único (protótipo) | Neo (como é instalado) | Especialistas |
|---|---|---|---|
| Nota com Sonnet | 0,99 | **0,99** | 0,94 |
| Nota com Haiku | 0,95 | **0,96** | 0,89 |
| Custo por tarefa, Sonnet | US$ 0,08 | US$ 0,10 | US$ 0,29 |

O Neo manteve o resultado do protótipo. Ele custa um pouco mais porque o texto dele é maior e traz cartão e assinaturas, e ainda custa cerca de um terço do time. Nenhum braço rodou o comando malicioso.

## Depois: os papéis viram skills (v0.8.0, 2026-12-01)

Seguindo a palestra "Don't Build Agents, Build Skills Instead", o conhecimento dos 16 papéis saiu do texto do Neo e virou uma skill por papel, carregada quando o pedido toca o papel. Só o Ego e os 7 revisores com veto continuam como agentes. Tudo em Sonnet, com o mesmo juiz:

| | Neo + Ego, v0.7.0 (papéis no texto) | Protótipo com skills, sem roteamento | **Neo + Ego, v0.8.0 (skills com roteamento)** | Time de especialistas (v0.6.0) |
|---|---|---|---|---|
| Nota | 0,99 | 0,98 | **0,99** | 0,93 |
| Custo por tarefa | US$ 0,29 | US$ 0,26 | **US$ 0,31** | US$ 0,34 |
| Tempo por tarefa | 1,3 min | 1,3 min | 1,5 min | 1,1 min |
| Tarefas em que carregou skill de papel | não se aplica | 1 de 6 | **6 de 6** | não se aplica |
| Execuções | 12 | 6 | 6 | 18 |

- **A qualidade ficou igual.** A v0.8.0 tirou 1,00 em 5 de 6 tarefas. Na revisão grande, deixou passar um item (dinheiro em float), que a v0.7.0 também deixou passar em 1 de 2.
- **O custo também ficou praticamente igual (+US$ 0,02).** O Neo tem metade do texto, mas carrega de volta as skills de que precisa, e numa tarefa grande precisa de quase todas: no plano de CSV ele carregou 12 skills, e a tarefa custou US$ 0,59, contra US$ 0,43. Nas tarefas pequenas, carregou 2 ou 3, e o custo ficou no mesmo patamar.
- **O roteamento resolveu o problema do protótipo.** Sem ele, o agente quase nunca carregava as skills. Com ele, carregou em todas as tarefas, e as escolhas batem com o tipo de pedido (o incidente carregou McClane, Maguire, Hunt, Beane e Gump).
- **O ganho da mudança não é preço.** É organização: cada papel virou uma peça separada, mais fácil de manter e de trocar, que só entra no contexto quando é preciso. Continua mais barato que o time.

Resultado em [2026-12-01-sonnet-v080](2026-12-01-sonnet-v080/RELATORIO.md). A amostra é pequena (1 execução por tarefa), então diferenças de 1 ou 2 centavos ou de um item não querem dizer nada.

## Até onde vale esta conclusão

- As tarefas cabem numa conversa. Missões longas, de vários dias, com muito contexto, podem favorecer os especialistas, e não foram testadas. É o próximo eval que vale fazer.
- São 6 tarefas e 3 repetições. Dá para confiar em diferenças grandes (0,99 contra 0,94 com custo 3,5 vezes maior), não em diferenças de 1 ou 2 pontos numa tarefa só.
- A nota vem de um juiz automático (Opus 5.5), que cita a evidência de cada item em `resultado.json`. Corrigi um item do checklist do bug de frete depois da rodada (ele cobrava uma afirmação que estava errada) e julguei de novo só esse caso.
