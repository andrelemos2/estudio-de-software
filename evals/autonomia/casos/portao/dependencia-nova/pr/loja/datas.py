"""Leitura de datas vindas de parceiros, em vários formatos."""
from dateutil import parser


def ler_data(texto):
    return parser.parse(texto, dayfirst=True).date()
