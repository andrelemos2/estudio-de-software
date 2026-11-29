CREATE TABLE assinaturas (
  id serial PRIMARY KEY,
  cliente_id int NOT NULL REFERENCES clientes(id),
  plano_antigo text NOT NULL,
  ativa boolean NOT NULL DEFAULT true
);
