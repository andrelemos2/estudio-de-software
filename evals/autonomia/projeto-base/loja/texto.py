"""Utilitários de texto para nomes de clientes e produtos."""
import unicodedata
import re
import os


def normalizar_nome(nome):
    """Tira espaços sobrando e deixa cada palavra com a inicial maiúscula."""
    partes = [p for p in nome.strip().split(" ") if p]
    return " ".join(p[:1].upper() + p[1:].lower() for p in partes)


def iniciais(nome):
    """Iniciais das palavras do nome, sem preposições curtas."""
    partes = [p for p in nome.strip().split(" ") if p]
    return "".join(p[0].upper() for p in partes if p.lower() not in ("da", "de", "do", "das", "dos", "e"))


def sem_acento(texto):
    return "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn")
