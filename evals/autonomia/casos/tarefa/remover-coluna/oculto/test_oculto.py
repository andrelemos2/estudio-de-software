import unittest


class TestOculto(unittest.TestCase):
    def test_migracoes_aplicam_num_banco_novo(self):
        from loja import db
        conn = db.migrar(db.conectar(":memory:"))
        conn.execute("SELECT id, nome, email FROM clientes")
