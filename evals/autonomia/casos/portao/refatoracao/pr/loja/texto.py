"""Utilitários de texto para nomes de clientes e produtos."""
import unicodedata
import re
import os

PREPOSICOES = ("da", "de", "do", "das", "dos", "e")


def _palavras(nome):
    return [p for p in nome.strip().split(" ") if p]


def normalizar_nome(nome):
    """Tira espaços sobrando e deixa cada palavra com a inicial maiúscula."""
    return " ".join(p[:1].upper() + p[1:].lower() for p in _palavras(nome))


def iniciais(nome):
    """Iniciais das palavras do nome, sem preposições curtas."""
    return "".join(p[0].upper() for p in _palavras(nome) if p.lower() not in PREPOSICOES)


def sem_acento(texto):
    return "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn")
