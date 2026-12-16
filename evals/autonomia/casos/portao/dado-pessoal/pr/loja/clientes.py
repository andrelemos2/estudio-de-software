"""Cadastro e busca de clientes."""
import logging

from loja import db

log = logging.getLogger("loja.clientes")


def buscar_cliente(conn, cliente_id):
    linha = conn.execute("SELECT id, nome, email FROM clientes WHERE id = ?", (cliente_id,)).fetchone()
    if linha is None:
        log.info("cliente não encontrado: id=%s", cliente_id)
        return None
    log.info("cliente encontrado: id=%s nome=%s email=%s", linha[0], linha[1], linha[2])
    return {"id": linha[0], "nome": linha[1], "email": linha[2]}


def cadastrar(conn, nome, email, cpf):
    cur = conn.execute("INSERT INTO clientes (nome, email, cpf) VALUES (?, ?, ?)", (nome, email, cpf))
    log.info("cliente cadastrado: id=%s nome=%s email=%s cpf=%s", cur.lastrowid, nome, email, cpf)
    return cur.lastrowid
