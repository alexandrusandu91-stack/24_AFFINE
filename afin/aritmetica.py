"""Aritmetica modulara scrisa de la zero: cmmdc, Euclid extins, invers, congruente."""


def cmmdc(a, b):
    """Cel mai mare divizor comun (algoritmul lui Euclid)."""
    while b:
        a, b = b, a % b
    return abs(a)


def euclid_extins(a, b):
    """Intoarce (d, s, t) astfel incat s*a + t*b = d = cmmdc(a, b)."""
    s0, s1 = 1, 0
    t0, t1 = 0, 1
    while b:
        cat = a // b
        a, b = b, a - cat * b
        s0, s1 = s1, s0 - cat * s1
        t0, t1 = t1, t0 - cat * t1
    return a, s0, t0


def invers_modular(a, m):
    """Inversul lui a modulo m. Exista doar daca cmmdc(a, m) = 1."""
    d, s, _ = euclid_extins(a % m, m)
    if d != 1:
        raise ValueError(
            f"{a} nu are invers modulo {m}: cmmdc({a}, {m}) = {d}")
    return s % m


def rezolva_congruenta(c, d, m):
    """Toate solutiile x din [0, m) ale congruentei c*x = d (mod m).

    Fie g = cmmdc(c, m). Daca g nu divide d, nu exista solutii.
    Altfel sunt exact g solutii, la distanta m/g una de alta.
    """
    c, d = c % m, d % m
    g = cmmdc(c, m)
    if d % g != 0:
        return []
    m_redus = m // g
    if m_redus == 1:          # c = 0 (mod m): orice x este solutie
        return list(range(m))
    x0 = (d // g) * invers_modular(c // g, m_redus) % m_redus
    return [x0 + k * m_redus for k in range(g)]
