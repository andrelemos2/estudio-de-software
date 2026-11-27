# Revisão de Segurança: Exportar pedidos em CSV
Dono: Hunt

## Rodada 1 (2026-11-20) — Veredito: BLOQUEADO
| Severidade | Onde | Como explorar | Como corrigir |
|---|---|---|---|
| Alta | `OrderCsvSerializer` | arquivo encaminhado por e-mail expõe CPF completo de todos os compradores | mascarar como `***.456.789-**` |
| Média | link assinado | link sem expiração pode vazar em encaminhamento | expirar em 24 h |
| Baixa | CSV | célula começando com `=` vira fórmula no Excel (CSV injection) | prefixar com `'` |

## Rodada 2 (2026-11-21) — Veredito: OK
Os três achados corrigidos e com teste.

## LGPD
Dados: nome, e-mail e documento do comprador. Base legal: execução de contrato. Arquivo temporário apagado em 24 h.
