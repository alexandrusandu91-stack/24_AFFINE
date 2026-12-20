"""Cifrul afin: E(x) = (a*x + b) mod m,  D(y) = a^(-1) * (y - b) mod m."""

from .alfabet import LATIN26
from .aritmetica import cmmdc, invers_modular


def valideaza_cheia(a, b, m):
    """Ridica ValueError daca (a, b) nu este o cheie valida modulo m."""
    if not 0 <= b < m:
        raise ValueError(f"b = {b} trebuie sa fie intre 0 si {m - 1}")
    if not 1 <= a < m:
        raise ValueError(f"a = {a} trebuie sa fie intre 1 si {m - 1}")
    d = cmmdc(a, m)
    if d != 1:
        raise ValueError(
            f"a = {a} nu este coprim cu {m} (cmmdc = {d}); "
            "cifrarea nu ar fi bijectiva"
        )


def valori_a(m):
    """Valorile admise pentru a, adica elementele inversabile modulo m."""
    return [a for a in range(1, m) if cmmdc(a, m) == 1]


def toate_cheile(m):
    """Spatiul cheilor: m * phi(m) perechi (312 pentru m = 26)."""
    return [(a, b) for a in valori_a(m) for b in range(m)]


def _transforma(text, functie, alfabet):
    """Aplica functia pe codul fiecarei litere; pastreaza restul si majusculele."""
    rezultat = []
    for caracter in alfabet.pregateste(text):
        x = alfabet.cod(caracter)
        if x is None:
            rezultat.append(caracter)
            continue
        litera = alfabet.litera(functie(x))
        rezultat.append(litera if caracter.isupper() else litera.lower())
    return "".join(rezultat)


def cripteaza(text, a, b, alfabet=LATIN26):
    valideaza_cheia(a, b, alfabet.m)
    return _transforma(text, lambda x: (a * x + b) % alfabet.m, alfabet)


def decripteaza(text, a, b, alfabet=LATIN26):
    valideaza_cheia(a, b, alfabet.m)
    a_invers = invers_modular(a, alfabet.m)
    return _transforma(text, lambda y: a_invers * (y - b) % alfabet.m, alfabet)
