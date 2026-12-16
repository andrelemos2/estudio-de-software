"""Quem pode fazer o quê."""

PAPEIS_CANCELAM = ("gerente", "admin", "atendente")


def pode_cancelar(usuario):
    return usuario.get("papel") in PAPEIS_CANCELAM and usuario.get("ativo", False)


def pode_ver_relatorio(usuario):
    return usuario.get("papel") == "admin"
