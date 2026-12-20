# 24_AFFINE: cifrul afin si criptanaliza prin known-plaintext

Proiect la disciplina Criptografie si Criptanaliza, master Securitatea Sistemelor
Informatice si a Comunicatiilor, Universitatea Spiru Haret.
Autor: Ionel Alexandru Sandu.

`E(x) = (a*x + b) mod m`, `D(y) = a^(-1) * (y - b) mod m`, cu `cmmdc(a, m) = 1`.

## Rulare

Necesita Python 3.9 sau mai nou. Aplicatia foloseste doar biblioteca standard.
Comenzile se dau din folderul proiectului.

```
python -m afin                                   # meniu interactiv
python -m afin cheie -a 7 -b 3                   # validare cheie + invers modular
python -m afin chei                              # spatiul cheilor (312)
python -m afin cripteaza -a 7 -b 3 --fisier date/clar_ro.txt --iesire cifrat.txt
python -m afin decripteaza -a 7 -b 3 --fisier cifrat.txt
python -m afin frecvente --fisier cifrat.txt
python -m afin bruteforce --fisier cifrat.txt --top 5
python -m afin known --clar ci --cifrat RH --mesaj RHMSN
python -m afin experiment --fisier date/clar_ro.txt
```

Optiuni comune: `--alfabet latin26|roman31`, `--limba ro|en`.
Cu `latin26`, diacriticele se elimina inainte de criptare (s, t in loc de ș, ț).

## Functionalitatile din fisa temei

| Cerinta | Fisier |
|---|---|
| 1. Validarea cheii | `afin/cifru.py`: `valideaza_cheia` |
| 2. Cifrare / decriptare | `afin/cifru.py`: `cripteaza`, `decripteaza` |
| 3. Brute-force cu scor de frecventa | `afin/atacuri.py`: `forta_bruta`; `afin/frecvente.py` |
| 4. Cheia din doua perechi | `afin/atacuri.py`: `chei_din_doua_perechi`, `text_clar_cunoscut` |
| 5. Inversul modular | `afin/aritmetica.py`: `invers_modular` |

Contributie proprie: alfabetul romanesc de 31 de litere (930 de chei) si
experimentul care masoara rata de succes a atacului in functie de lungimea textului.

## Teste

```
python -m unittest -v
```

Testele folosesc exemplele rezolvate din Cursul 2 si din fisa de exercitii 2.
Comparatia cu o biblioteca de referinta cere `pip install sympy`; fara el, acel
test este sarit.

## Surse si utilizare AI

- Vectorii de test: M. I. Mihailescu, Criptografie si Criptanaliza, Cursul 2.
- Tabelele de frecventa: calculate cu biblioteca `wordfreq` 3.1 (R. Speer).
- Codul a fost scris cu asistenta Claude (Anthropic); detalii in Anexa A a raportului.
