-- 0142_canal_venda.sql
BEGIN;
ALTER TABLE pedidos ADD COLUMN canal_venda text DEFAULT 'app';
-- recria índices da tabela para incluir a nova coluna
DROP INDEX IF EXISTS idx_pedidos_cliente_id;
DROP INDEX IF EXISTS idx_pedidos_status;
CREATE INDEX idx_pedidos_status_canal ON pedidos (status, canal_venda);
COMMIT;
