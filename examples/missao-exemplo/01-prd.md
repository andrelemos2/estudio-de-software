# PRD: Exportar pedidos em CSV
Dono: Morpheus

## Problema
Clientes pedem ao suporte, em média 40 vezes por semana, uma planilha dos pedidos do mês. O suporte gasta cerca de 6 horas semanais montando isso à mão.

## Objetivo
O próprio cliente exporta os pedidos de um período em CSV.

## Não-objetivos
Excel, agendamento de envio, colunas personalizáveis.

## Critérios de aceite
- **Dado** um usuário com permissão de ver pedidos, **quando** escolhe um período de até 31 dias e clica em Exportar, **então** recebe um CSV UTF-8 com cabeçalho e um pedido por linha.
- **Dado** mais de 50 mil pedidos no período, **quando** exporta, **então** recebe o arquivo por e-mail em até 10 minutos e vê um aviso na tela.
- **Dado** um usuário sem permissão, **quando** chama a exportação, **então** recebe 403.
- **Dado** o arquivo exportado, **então** documentos pessoais aparecem mascarados.

## Métricas
- Sucesso: pedidos de planilha ao suporte caem 80% em 30 dias.
- Guarda: p95 da tela de pedidos não piora.
