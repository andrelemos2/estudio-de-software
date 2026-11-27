# Tech Spec: Exportar pedidos em CSV
Dono: 007

## Desenho
- `GET /orders/export?from&to` com streaming até 50 mil linhas.
- Acima disso, job assíncrono na fila existente; link assinado por e-mail, válido por 24 h.

## Tarefas
- [x] [Q] endpoint com streaming e checagem de permissão
- [x] [Q] job assíncrono + e-mail com link assinado
- [x] [Q] mascarar documento pessoal (adicionado após revisão do Hunt)
- [x] [Trinity] botão Exportar com seletor de período, estados carregando / enviado por e-mail / erro

## Testes
Unitários do gerador de CSV; integração do endpoint com 403; T-800: carga com 200 mil pedidos.

## Rollout
Feature flag `orders_csv_export`: 5% → 50% → 100% em 3 dias. Rollback: desligar a flag.
