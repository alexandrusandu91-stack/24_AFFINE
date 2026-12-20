"""Frecventele literelor si scorul chi-patrat.

Tabelele (procente) sunt calculate din cele mai frecvente 50 000 de cuvinte ale
bibliotecii wordfreq 3.1, ponderate cu frecventa lor.
"""

from .alfabet import LATIN26, ROMAN31

_RO26 = [13.929, 0.951, 5.120, 3.797, 11.892, 1.278, 0.841, 0.385, 11.417,
         0.258, 0.073, 4.737, 3.096, 6.722, 4.451, 3.141, 0.003, 6.941,
         5.289, 7.531, 5.957, 1.234, 0.059, 0.174, 0.082, 0.641]

_RO31 = [10.622, 2.789, 0.513, 0.951, 5.120, 3.798, 11.892, 1.278, 0.841,
         0.385, 10.272, 1.146, 0.258, 0.073, 4.738, 3.096, 6.723, 4.451,
         3.141, 0.003, 6.942, 4.109, 1.180, 6.553, 0.979, 5.957, 1.234,
         0.059, 0.174, 0.082, 0.641]

_EN26 = [8.190, 1.576, 2.930, 3.701, 12.023, 2.199, 2.131, 5.071, 7.359,
         0.219, 0.871, 4.131, 2.550, 7.052, 7.946, 1.993, 0.085, 5.983,
         6.401, 9.284, 2.907, 1.058, 1.991, 0.186, 2.085, 0.078]

_TABELE = {
    ("ro", LATIN26.nume): _RO26,
    ("ro", ROMAN31.nume): _RO31,
    ("en", LATIN26.nume): _EN26,
}

# O litera foarte rara (Q in romana: 0,003%) ar domina singura scorul, pentru ca
# frecventa asteptata este la numitor. Pragul minim tine scorurile comparabile.
# Masurat: un prag de pana la 0.1 nu schimba rata de succes; unul mai mare o scade.
PRAG_MINIM = 0.1


def frecvente_limba(limba, alfabet):
    """Probabilitatea asteptata a fiecarei litere (suma este 1)."""
    try:
        tabel = _TABELE[(limba, alfabet.nume)]
    except KeyError:
        raise ValueError(
            f"nu exista tabel pentru limba '{limba}' si alfabetul '{alfabet.nume}'"
        ) from None
    ajustat = [max(p, PRAG_MINIM) for p in tabel]
    total = sum(ajustat)
    return [p / total for p in ajustat]


def numara_litere(coduri, m):
    """Numarul de aparitii pentru fiecare cod 0..m-1."""
    aparitii = [0] * m
    for x in coduri:
        aparitii[x] += 1
    return aparitii


def chi_patrat(aparitii, asteptate):
    """Suma (observat - asteptat)^2 / asteptat. Mai mic = mai apropiat de limba."""
    n = sum(aparitii)
    return sum((o - n * p) ** 2 / (n * p) for o, p in zip(aparitii, asteptate))
