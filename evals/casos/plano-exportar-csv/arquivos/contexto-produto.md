# Contexto: Rango, app de delivery

- Painel web do restaurante (React) e app do cliente (React Native). Backend em Node + Postgres.
- 4.200 restaurantes ativos. A maior rede tem 310 lojas e 2,1 milhões de pedidos no último ano.
- Tabela `pedidos`: id, restaurante_id, loja_id, cliente_nome, cliente_telefone, endereco_entrega, itens (jsonb), total, status, criado_em.
- Usuários do painel têm papéis: dono (vê todas as lojas da rede), gerente (vê só a própria loja) e atendente.
- Hoje o painel mostra os pedidos em uma tabela paginada de 50 em 50.
- Sem feature flags hoje; deploy contínuo na main.
