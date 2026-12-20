"""Interfata: comenzi in terminal sau meniu interactiv (fara argumente)."""

import argparse
import sys

from .alfabet import ALFABETE
from .aritmetica import cmmdc, euclid_extins
from .atacuri import explica_atacul, forta_bruta, ordoneaza_cheile, text_clar_cunoscut
from .cifru import cripteaza, decripteaza, toate_cheile, valideaza_cheia, valori_a
from .experiment import rata_de_succes
from .frecvente import numara_litere


def citeste_fisier(cale):
    with open(cale, encoding="utf-8-sig") as fisier:
        return fisier.read()


def scurteaza(text, lungime=70):
    text = " ".join(text.split())
    return text if len(text) <= lungime else text[:lungime - 3] + "..."


# ---------- afisare ----------

def arata_cheia(a, b, alfabet):
    m = alfabet.m
    print(f"Alfabet {alfabet.nume}, m = {m}, cheia (a, b) = ({a}, {b})")
    print(f"cmmdc({a}, {m}) = {cmmdc(a, m)}")
    valideaza_cheia(a, b, m)
    _, s, t = euclid_extins(a, m)
    inv = s % m
    print(f"Euclid extins: ({s})*{a} + ({t})*{m} = 1")
    print(f"Inversul: {a}^(-1) = {inv} (mod {m}), verificare {a}*{inv} mod {m} = {a * inv % m}")
    print(f"Cheie VALIDA.  E(x) = {a}x + {b} mod {m},  D(y) = {inv}(y - {b}) mod {m}")


def arata_spatiul_cheilor(alfabet):
    valori = valori_a(alfabet.m)
    print(f"Valori admise pentru a ({len(valori)}): {', '.join(map(str, valori))}")
    print(f"Numar de chei: {len(valori)} * {alfabet.m} = {len(toate_cheile(alfabet.m))}")


def arata_frecvente(text, alfabet):
    aparitii = numara_litere(alfabet.coduri(text), alfabet.m)
    total = sum(aparitii)
    if not total:
        raise ValueError("textul nu contine nicio litera din alfabet")
    print(f"{total} litere")
    for x in sorted(range(alfabet.m), key=lambda x: -aparitii[x]):
        if aparitii[x]:
            procent = 100 * aparitii[x] / total
            print(f"  {alfabet.litera(x)} {aparitii[x]:5d} {procent:6.2f}%  {'#' * round(2 * procent)}")


def arata_candidati(candidati):
    print(f"{'loc':>3} {'a':>3} {'b':>3} {'chi-patrat':>11}  text decriptat")
    for loc, c in enumerate(candidati, 1):
        print(f"{loc:>3} {c.a:>3} {c.b:>3} {c.scor:>11.2f}  {scurteaza(c.text)}")


def arata_text_clar_cunoscut(clar, cifrat, mesaj, limba, alfabet):
    print("Calcul pe primele doua litere clare diferite:")
    for linie in explica_atacul(clar, cifrat, alfabet):
        print("  " + linie)
    chei = text_clar_cunoscut(clar, cifrat, alfabet)
    if not chei:
        print("Nicio cheie afina nu este compatibila cu perechile date.")
        return
    print(f"Chei compatibile cu toate perechile ({len(chei)}): "
          + ", ".join(map(str, chei)))
    if mesaj:
        print("Mesajul decriptat:")
        arata_candidati(ordoneaza_cheile(mesaj, chei, limba, alfabet))


def arata_experiment(text, limba, alfabet, incercari):
    print(f"Limba {limba}, alfabet {alfabet.nume}, {incercari} incercari pe lungime")
    for lungime, procent in rata_de_succes(text, limba, alfabet, incercari=incercari):
        print(f"  {lungime:4d} litere  {procent:5.1f}%  {'#' * round(procent / 2.5)}")


# ---------- linia de comanda ----------

def construieste_parser():
    comun = argparse.ArgumentParser(add_help=False)
    comun.add_argument("--alfabet", choices=ALFABETE, default="latin26")
    comun.add_argument("--limba", choices=("ro", "en"), default="ro")

    intrare = argparse.ArgumentParser(add_help=False)
    sursa = intrare.add_mutually_exclusive_group(required=True)
    sursa.add_argument("--text")
    sursa.add_argument("--fisier", help="fisier text UTF-8")

    cheie = argparse.ArgumentParser(add_help=False)
    cheie.add_argument("-a", type=int, required=True)
    cheie.add_argument("-b", type=int, required=True)

    parser = argparse.ArgumentParser(
        prog="python -m afin", description="Cifrul afin si criptanaliza lui")
    comenzi = parser.add_subparsers(dest="comanda")
    comenzi.add_parser("cheie", parents=[comun, cheie], help="valideaza cheia si arata inversul")
    comenzi.add_parser("chei", parents=[comun], help="arata spatiul cheilor")
    for nume in ("cripteaza", "decripteaza"):
        p = comenzi.add_parser(nume, parents=[comun, cheie, intrare])
        p.add_argument("--iesire", help="salveaza rezultatul in acest fisier")
    comenzi.add_parser("frecvente", parents=[comun, intrare], help="numara literele")
    p = comenzi.add_parser("bruteforce", parents=[comun, intrare], help="incearca toate cheile")
    p.add_argument("--top", type=int, default=5)
    p = comenzi.add_parser("known", parents=[comun], help="atac known-plaintext")
    p.add_argument("--clar", required=True, help="fragmentul clar cunoscut")
    p.add_argument("--cifrat", required=True, help="fragmentul cifrat corespunzator")
    p.add_argument("--mesaj", help="mesajul cifrat complet, de decriptat cu cheia gasita")
    p = comenzi.add_parser("experiment", parents=[comun, intrare],
                           help="rata de succes in functie de lungime")
    p.add_argument("--incercari", type=int, default=200)
    return parser


def ruleaza_comanda(arg):
    alfabet = ALFABETE[arg.alfabet]
    text = None
    if getattr(arg, "fisier", None):
        text = citeste_fisier(arg.fisier)
    elif getattr(arg, "text", None) is not None:
        text = arg.text

    if arg.comanda == "cheie":
        arata_cheia(arg.a, arg.b, alfabet)
    elif arg.comanda == "chei":
        arata_spatiul_cheilor(alfabet)
    elif arg.comanda in ("cripteaza", "decripteaza"):
        functie = cripteaza if arg.comanda == "cripteaza" else decripteaza
        rezultat = functie(text, arg.a, arg.b, alfabet)
        if arg.iesire:
            with open(arg.iesire, "w", encoding="utf-8") as fisier:
                fisier.write(rezultat)
            print(f"Rezultat salvat in {arg.iesire}")
        else:
            print(rezultat)
    elif arg.comanda == "frecvente":
        arata_frecvente(text, alfabet)
    elif arg.comanda == "bruteforce":
        if arg.top < 1:
            raise ValueError("--top trebuie sa fie cel putin 1")
        print(f"S-au incercat {len(toate_cheile(alfabet.m))} chei.")
        arata_candidati(forta_bruta(text, arg.limba, alfabet, arg.top))
    elif arg.comanda == "known":
        arata_text_clar_cunoscut(arg.clar, arg.cifrat, arg.mesaj, arg.limba, alfabet)
    elif arg.comanda == "experiment":
        if arg.incercari < 1:
            raise ValueError("--incercari trebuie sa fie cel putin 1")
        arata_experiment(text, arg.limba, alfabet, arg.incercari)


# ---------- meniul interactiv ----------

MENIU = """
=== Cifrul afin ({alfabet}, limba {limba}) ===
1. Verifica o cheie si calculeaza inversul
2. Cripteaza
3. Decripteaza
4. Brute-force cu scor de frecventa
5. Atac known-plaintext
6. Frecventa literelor
7. Schimba alfabetul / limba
0. Iesire"""


def _intreg(mesaj):
    raspuns = input(mesaj).strip()
    try:
        return int(raspuns)
    except ValueError:
        raise ValueError(f"'{raspuns}' nu este un numar intreg") from None


def _alege(mesaj, optiuni):
    raspuns = input(f"{mesaj} ({'/'.join(optiuni)}): ").strip().lower()
    if raspuns not in optiuni:
        raise ValueError(f"optiune necunoscuta: '{raspuns}'")
    return raspuns


def meniu():
    alfabet, limba = ALFABETE["latin26"], "ro"
    while True:
        print(MENIU.format(alfabet=alfabet.nume, limba=limba))
        try:
            optiune = input("Optiunea: ").strip()
            if optiune == "0":
                return
            if optiune == "1":
                arata_cheia(_intreg("a = "), _intreg("b = "), alfabet)
            elif optiune in ("2", "3"):
                a, b = _intreg("a = "), _intreg("b = ")
                valideaza_cheia(a, b, alfabet.m)
                functie = cripteaza if optiune == "2" else decripteaza
                print("Rezultat:", functie(input("Text: "), a, b, alfabet))
            elif optiune == "4":
                arata_candidati(forta_bruta(input("Text cifrat: "), limba, alfabet))
            elif optiune == "5":
                clar = input("Fragment clar cunoscut: ")
                cifrat = input("Fragmentul cifrat corespunzator: ")
                mesaj = input("Mesaj cifrat complet (Enter = sari): ")
                arata_text_clar_cunoscut(clar, cifrat, mesaj, limba, alfabet)
            elif optiune == "6":
                arata_frecvente(input("Text: "), alfabet)
            elif optiune == "7":
                alfabet = ALFABETE[_alege("Alfabet", list(ALFABETE))]
                # Alfabetul de 31 de litere are sens doar pentru romana.
                limba = "ro" if alfabet.m == 31 else _alege("Limba", ["ro", "en"])
            else:
                print("Optiune necunoscuta.")
        except ValueError as eroare:
            print("Eroare:", eroare)
        except (EOFError, KeyboardInterrupt):
            print()
            return


def main(argumente=None):
    # Consola Windows nu foloseste mereu UTF-8; fara asta s si t cu virgula dau eroare.
    for flux in (sys.stdout, sys.stderr):
        if hasattr(flux, "reconfigure"):
            flux.reconfigure(encoding="utf-8")
    arg = construieste_parser().parse_args(argumente)
    if arg.comanda is None:
        meniu()
        return 0
    try:
        ruleaza_comanda(arg)
    except (ValueError, OSError) as eroare:
        print(f"Eroare: {eroare}", file=sys.stderr)
        return 1
    return 0
