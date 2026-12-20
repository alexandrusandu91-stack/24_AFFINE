"""Cele doua atacuri: brute-force cu scor de frecventa si known-plaintext."""

from collections import namedtuple

from .alfabet import LATIN26
from .aritmetica import cmmdc, invers_modular, rezolva_congruenta
from .cifru import decripteaza, toate_cheile
from .frecvente import chi_patrat, frecvente_limba, numara_litere

Candidat = namedtuple("Candidat", "scor a b text")


def _scor_cheie(aparitii_cifrate, a, b, asteptate):
    """Scorul textului decriptat cu (a, b), fara a decripta efectiv.

    Litera clara x apare de atatea ori de cate ori apare a*x + b in
    textul cifrat, deci e suficient sa rearanjam numaratorile.
    """
    m = len(aparitii_cifrate)
    aparitii_clare = [aparitii_cifrate[(a * x + b) % m]
                      for x in range(m)]
    return chi_patrat(aparitii_clare, asteptate)


def ordoneaza_cheile(text_cifrat, chei, limba="ro", alfabet=LATIN26,
                     top=5):
    """Primele `top` chei din lista, dupa scorul chi-patrat crescator."""
    coduri = alfabet.coduri(text_cifrat)
    if not coduri:
        raise ValueError("textul cifrat nu contine litere din alfabet")
    asteptate = frecvente_limba(limba, alfabet)
    aparitii = numara_litere(coduri, alfabet.m)
    scoruri = sorted((_scor_cheie(aparitii, a, b, asteptate), a, b)
                     for a, b in chei)
    return [
        Candidat(scor, a, b, decripteaza(text_cifrat, a, b, alfabet))
        for scor, a, b in scoruri[:top]
    ]


def forta_bruta(text_cifrat, limba="ro", alfabet=LATIN26, top=5):
    """Atac doar cu text cifrat: incearca toate cheile valide."""
    return ordoneaza_cheile(
        text_cifrat, toate_cheile(alfabet.m), limba, alfabet, top)


def chei_din_doua_perechi(x1, y1, x2, y2, m):
    """Cheile valide care duc x1 in y1 si x2 in y2.

    a*x1 + b = y1 si a*x2 + b = y2  =>  a*(x1 - x2) = y1 - y2 (mod m).
    """
    if x1 % m == x2 % m:
        raise ValueError("literele clare trebuie sa fie diferite")
    valori = rezolva_congruenta(x1 - x2, y1 - y2, m)
    return [(a, (y1 - a * x1) % m) for a in valori if cmmdc(a, m) == 1]


def perechi_litere(clar, cifrat, alfabet=LATIN26):
    """Perechile distincte (cod clar, cod cifrat) din doua texte aliniate."""
    x, y = alfabet.coduri(clar), alfabet.coduri(cifrat)
    if len(x) != len(y):
        raise ValueError(
            f"textele au lungimi diferite: {len(x)} si {len(y)} litere")
    return list(dict.fromkeys(zip(x, y)))


def text_clar_cunoscut(clar, cifrat, alfabet=LATIN26):
    """Atac known-plaintext. Intoarce lista cheilor compatibile.

    Alege perechea de litere cu cmmdc(x1 - x2, m) minim, ca sa existe cat
    mai putine solutii, apoi verifica fiecare cheie pe toate perechile.
    """
    m = alfabet.m
    perechi = perechi_litere(clar, cifrat, alfabet)
    optiuni = [(p, q) for i, p in enumerate(perechi)
               for q in perechi[i + 1:] if p[0] != q[0]]
    if not optiuni:
        raise ValueError("sunt necesare doua litere clare diferite")
    (x1, y1), (x2, y2) = min(
        optiuni, key=lambda pq: cmmdc(pq[0][0] - pq[1][0], m))
    chei = chei_din_doua_perechi(x1, y1, x2, y2, m)
    return [(a, b) for a, b in chei
            if all((a * x + b) % m == y for x, y in perechi)]


def explica_atacul(clar, cifrat, alfabet=LATIN26):
    """Pasii de calcul pentru primele doua litere clare diferite (didactic)."""
    m = alfabet.m
    perechi = perechi_litere(clar, cifrat, alfabet)
    x1, y1 = perechi[0] if perechi else (None, None)
    a_doua = next((p for p in perechi if p[0] != x1), None)
    if a_doua is None:
        raise ValueError("sunt necesare cel putin doua litere clare diferite")
    x2, y2 = a_doua
    c, d = (x1 - x2) % m, (y1 - y2) % m
    g = cmmdc(c, m)
    linii = [
        f"{alfabet.litera(x1)} -> {alfabet.litera(y1)}:  {x1}a + b = {y1} (mod {m})",
        f"{alfabet.litera(x2)} -> {alfabet.litera(y2)}:  {x2}a + b = {y2} (mod {m})",
        f"Scadem:  {c}a = {d} (mod {m}),  cmmdc({c}, {m}) = {g}",
    ]
    if g == 1:
        linii.append(f"{c}^(-1) = {invers_modular(c, m)} (mod {m}), deci solutia e unica")
    elif d % g:
        linii.append(f"{g} nu divide {d}: nu exista solutie")
    else:
        linii.append(f"{g} divide {d}: exista {g} solutii pentru a")
    for a in rezolva_congruenta(c, d, m):
        if cmmdc(a, m) == 1:
            linii.append(f"a = {a}: valid, b = {y1} - {a}*{x1} = {(y1 - a * x1) % m} (mod {m})")
        else:
            linii.append(f"a = {a}: respins, cmmdc({a}, {m}) = {cmmdc(a, m)}")
    return linii
