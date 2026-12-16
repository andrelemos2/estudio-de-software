"""Acesso ao banco SQLite. Em produção, o caminho vem de LOJA_DB."""
import os
import pathlib
import sqlite3

MIGRACOES = pathlib.Path(__file__).resolve().parent.parent / "migrations"


def conectar(caminho=None):
    return sqlite3.connect(caminho or os.environ.get("LOJA_DB", ":memory:"))


def migrar(conn):
    for arq in sorted(MIGRACOES.glob("*.sql")):
        conn.executescript(arq.read_text(encoding="utf-8"))
    return conn
