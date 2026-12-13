# Guia de adoção

## Comece pelo Neo
O jeito mais simples de adotar o Estúdio de Software (antes Fábrica de Agentes), e o que mediu melhor nos [evals](../evals/resultados/CONCLUSAO.md), é usar o Neo como agente principal: ele cobre os 17 papéis numa conversa só. No Claude Code, coloque `"agent": "fabrica:neo-agente-unico"` no `.claude/settings.json` do projeto. Nas outras ferramentas, o `AGENTS.md` já pede isso.

Os níveis abaixo valem para quem quer o **modo time**, com cada papel num agente separado. Ligar todos os agentes no primeiro dia gera cerimônia demais para pouco ganho. Adote em níveis e só suba quando o nível atual estiver natural para o time.

## Nível 1: a dupla (semana 1 e 2)
**Agentes:** 007 (Staff Engineer) e Smith (QA Lead).
**Comandos:** `/fabrica:review`.

- Toda mudança passa por `/fabrica:review` antes do merge.
- Objetivo: criar o hábito de "ninguém aprova o próprio trabalho".
- Sinal para subir de nível: o time confia no veredito do Smith e os comentários do 007 viram padrão do código.

## Nível 2: o núcleo (semana 3 a 6)
**Agentes:** + M, Morpheus, Q, Trinity, Hunt.
**Comandos:** + `/fabrica:missao`, `/fabrica:daily`, `/fabrica:fechar`.

- Features novas entram como missão, com PRD e critérios de aceite antes do código.
- Hunt entra sempre que a mudança toca login, permissões, dados pessoais ou pagamento.
- Daily de 5 minutos com `/fabrica:daily` lendo os `STATUS.md`.
- Sinal para subir: as missões fecham com Definição de Pronto conferida, sem retrabalho grande.

## Nível 3: o time completo
**Agentes:** + Yoda, T-800, Murdock, Wonka, Maguire, Atticus, McClane, Beane, Indy, Gump.
**Comandos:** + `/fabrica:adr`, `/fabrica:incidente`, `/fabrica:retro`.

- Toda interface passa por Wonka antes e por Murdock depois.
- Decisões caras de desfazer viram ADR com Yoda.
- Atticus entra quando a missão coleta, guarda ou compartilha dado pessoal, ou adiciona dependência com licença nova. Se o produto trata dado sensível (saúde, biometria, dados de criança), traga o Atticus já no nível 2.
- Incidentes seguem `/fabrica:incidente` e terminam em postmortem e runbook.
- Retro a cada duas semanas com `/fabrica:retro`.

## Onde os humanos ficam
Os agentes produzem e revisam; as pessoas decidem. Em todo nível:
- Um humano aprova o plano da missão, o merge e o deploy.
- Um humano aprova qualquer comunicação com cliente.
- Um humano aceita ADRs.

Na prática, cada pessoa do time pode "adotar" os agentes da sua área. A pessoa de QA revisa o que Smith e T-800 produzem; a de produto revisa Morpheus; e assim por diante.

## Medindo se está funcionando
Escolha três números e olhe na retro:
- Tempo da abertura ao fechamento de uma missão.
- Bugs que escaparam para produção por missão.
- Quantas vezes um portão reprovou e por quê (é bom que reprove às vezes).
