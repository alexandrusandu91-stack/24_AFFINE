"""Contributie proprie: cat text cifrat ii trebuie atacului brute-force?

Pentru fiecare lungime L se aleg fragmente aleatoare dintr-un text clar, se
cripteaza cu chei aleatoare si se numara de cate ori prima cheie propusa de
scorul chi-patrat este chiar cheia corecta.
"""

import random

from .atacuri import forta_bruta
from .cifru import cripteaza, toate_cheile

LUNGIMI = (10, 20, 30, 40, 60, 80, 100, 150, 200)


def rata_de_succes(text, limba, alfabet, lungimi=LUNGIMI, incercari=200, samanta=24):
    """Lista de perechi (lungime, procent de chei gasite din prima)."""
    generator = random.Random(samanta)      # samanta fixa: rezultate repetabile
    litere = "".join(alfabet.litera(x) for x in alfabet.coduri(text))
    if len(litere) < max(lungimi):
        raise ValueError(f"textul are {len(litere)} litere; minimum {max(lungimi)}")
    chei = toate_cheile(alfabet.m)
    rezultate = []
    for lungime in lungimi:
        reusite = 0
        for _ in range(incercari):
            start = generator.randrange(len(litere) - lungime + 1)
            a, b = generator.choice(chei)
            cifrat = cripteaza(litere[start:start + lungime], a, b, alfabet)
            primul = forta_bruta(cifrat, limba, alfabet, top=1)[0]
            reusite += (primul.a, primul.b) == (a, b)
        rezultate.append((lungime, 100 * reusite / incercari))
    return rezultate
