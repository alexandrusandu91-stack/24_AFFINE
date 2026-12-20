"""Teste automate. Rulare: python -m unittest -v"""

import contextlib
import io
import math
import os
import random
import tempfile
import unittest

from afin.alfabet import LATIN26, ROMAN31
from afin.aritmetica import cmmdc, euclid_extins, invers_modular, rezolva_congruenta
from afin.atacuri import chei_din_doua_perechi, forta_bruta, text_clar_cunoscut
from afin.cifru import cripteaza, decripteaza, toate_cheile, valideaza_cheia
from afin.frecvente import frecvente_limba
from afin.interfata import main

try:
    from sympy.crypto.crypto import encipher_affine
except ImportError:
    encipher_affine = None

# Cursul 2.2, exercitiul demonstrativ (cheia 11, 6)
CIFRAT_CURS = (
    "GHGCSXGWSPLGCQJLSXSQGJQTQTCYPYCSTSIGLGLYGXQHYLYXELNQTHYZHSXCQJLGHXQHYLYX"
    "YCYXYIGQJLYCDYTHYCELYWPSTNPLERGRQXXQHYLYXELGYWQQNQTXQIRGLEIGTGQGLNESGPEH"
    "LQDQLQCELYCHYWSTHWSJQCQYTHYPYTHLSGGJXGCFYQG")
# Fisa de exercitii 2, B3 (cheia 15, 20)
CIFRAT_B3 = (
    "YKRPIDURKHCETCIEWPNCRWDWEKTNUPYVCKUDIKLWUTCRKURDUTUPCLCNCUZIHGCEUHISCPKDKTC"
    "PCDCEKEUYWSLUPKPCFIDTUTIDYIRPCYXCHTCDCNKHDKSJUPWSUHUKHUYCETCBCPYKTKIXCKPCLC"
    "TULUEKKNKHYIPEEKXCKXCPKRKYURKCYUPCKLWTCFULPKHNCYPKLTUPCULPKSCDWPDKTCPC")


class TestAritmetica(unittest.TestCase):
    def test_cmmdc_si_euclid_extins(self):
        for a in range(60):
            for b in range(1, 60):
                d, s, t = euclid_extins(a, b)
                self.assertEqual(d, math.gcd(a, b))
                self.assertEqual(cmmdc(a, b), math.gcd(a, b))
                self.assertEqual(s * a + t * b, d)

    def test_inverse_mod_26_din_curs(self):
        inverse = {1: 1, 3: 9, 5: 21, 7: 15, 9: 3, 11: 19,
                   15: 7, 17: 23, 19: 11, 21: 5, 23: 17, 25: 25}
        for a, inv in inverse.items():
            self.assertEqual(invers_modular(a, 26), inv)

    def test_fara_invers(self):
        for a in (0, 2, 13, 26):
            with self.assertRaises(ValueError):
                invers_modular(a, 26)

    def test_congruente_fata_de_cautare_directa(self):
        for m in (26, 31):
            for c in range(m):
                for d in range(m):
                    asteptat = [x for x in range(m) if (c * x - d) % m == 0]
                    self.assertEqual(rezolva_congruenta(c, d, m), asteptat)


class TestCifru(unittest.TestCase):
    def test_vectori_din_curs(self):
        self.assertEqual(cripteaza("CIFRU", 7, 3), "RHMSN")
        self.assertEqual(decripteaza("RHMSN", 7, 3), "CIFRU")
        self.assertEqual(cripteaza("cheie", 5, 8), "srcwc")

    def test_numar_de_chei(self):
        self.assertEqual(len(toate_cheile(26)), 312)
        self.assertEqual(len(toate_cheile(31)), 930)

    def test_toate_cheile_sunt_reversibile(self):
        for alfabet in (LATIN26, ROMAN31):
            for a, b in toate_cheile(alfabet.m):
                cifrat = cripteaza(alfabet.litere, a, b, alfabet)
                self.assertEqual(len(set(cifrat)), alfabet.m)
                self.assertEqual(decripteaza(cifrat, a, b, alfabet), alfabet.litere)

    def test_chei_invalide(self):
        for a, b in ((13, 5), (2, 0), (0, 3), (27, 1), (5, 26), (5, -1)):
            with self.assertRaises(ValueError):
                valideaza_cheia(a, b, 26)

    def test_pastreaza_semne_si_majuscule(self):
        self.assertEqual(decripteaza(cripteaza("Salut, Ana! 123", 5, 8), 5, 8),
                         "Salut, Ana! 123")

    def test_diacritice(self):
        self.assertEqual(decripteaza(cripteaza("Știință", 5, 8), 5, 8), "Stiinta")
        cifrat = cripteaza("Știință şi ţară", 5, 8, ROMAN31)
        self.assertEqual(decripteaza(cifrat, 5, 8, ROMAN31), "Știință și țară")

    @unittest.skipIf(encipher_affine is None, "sympy nu este instalat")
    def test_comparatie_cu_sympy(self):
        generator = random.Random(1)
        for cheie in toate_cheile(26):
            text = "".join(generator.choices(LATIN26.litere, k=50))
            self.assertEqual(cripteaza(text, *cheie), encipher_affine(text, cheie))


class TestAtacuri(unittest.TestCase):
    def test_brute_force_pe_textele_din_curs(self):
        for cifrat, cheie, inceput in (
            (CIFRAT_CURS, (11, 6), "ATACULASUPRACIFRULUIAFIN"),
            (CIFRAT_B3, (15, 20), "CIFRULAFINESTEUSOR"),
        ):
            primul = forta_bruta(cifrat, "ro")[0]
            self.assertEqual((primul.a, primul.b), cheie)
            self.assertTrue(primul.text.startswith(inceput))

    def test_known_plaintext_din_curs(self):
        self.assertEqual(text_clar_cunoscut("ci", "RH"), [(7, 3)])
        self.assertEqual(text_clar_cunoscut("de", "OX"), [(9, 13)])
        self.assertEqual(text_clar_cunoscut("ca", "SK"), [(17, 10)])

    def test_known_plaintext_fata_de_cautare_directa(self):
        for x1 in range(26):
            for x2 in range(26):
                if x1 == x2:
                    continue
                for y1, y2 in ((0, 1), (3, 16), (7, 7), (20, 4)):
                    asteptat = [(a, b) for a, b in toate_cheile(26)
                                if (a * x1 + b) % 26 == y1 and (a * x2 + b) % 26 == y2]
                    self.assertEqual(chei_din_doua_perechi(x1, y1, x2, y2, 26), asteptat)

    def test_diferenta_13_da_12_chei(self):
        # A = 0 si N = 13: cazul cel mai nefavorabil pentru atacator
        chei = text_clar_cunoscut("AN", cripteaza("AN", 7, 3))
        self.assertEqual(len(chei), 12)
        self.assertIn((7, 3), chei)
        # a treia litera elimina ambiguitatea
        self.assertEqual(text_clar_cunoscut("ANB", cripteaza("ANB", 7, 3)), [(7, 3)])

    def test_perechi_incompatibile(self):
        self.assertEqual(text_clar_cunoscut("abc", "ABD"), [])

    def test_intrari_gresite(self):
        for clar, cifrat in (("aa", "BB"), ("ab", "C"), ("", "")):
            with self.assertRaises(ValueError):
                text_clar_cunoscut(clar, cifrat)
        with self.assertRaises(ValueError):
            forta_bruta("123 ?!")
        with self.assertRaises(ValueError):
            frecvente_limba("en", ROMAN31)


class TestInterfata(unittest.TestCase):
    def ruleaza(self, *argumente):
        iesire, erori = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(iesire), contextlib.redirect_stderr(erori):
            cod = main(list(argumente))
        return cod, iesire.getvalue(), erori.getvalue()

    def test_fisier_dus_intors(self):
        with tempfile.TemporaryDirectory() as dosar:
            clar, cifrat = (os.path.join(dosar, n) for n in ("clar.txt", "cifrat.txt"))
            with open(clar, "w", encoding="utf-8") as f:
                f.write("Proba de fisier.")
            self.assertEqual(self.ruleaza("cripteaza", "-a", "7", "-b", "3",
                                          "--fisier", clar, "--iesire", cifrat)[0], 0)
            cod, text, _ = self.ruleaza("decripteaza", "-a", "7", "-b", "3",
                                        "--fisier", cifrat)
            self.assertEqual((cod, text), (0, "Proba de fisier.\n"))

    def test_erori_fara_traceback(self):
        cod, _, erori = self.ruleaza("cripteaza", "-a", "13", "-b", "5", "--text", "x")
        self.assertEqual(cod, 1)
        self.assertIn("nu este coprim", erori)
        self.assertEqual(self.ruleaza("frecvente", "--fisier", "lipsa.txt")[0], 1)


if __name__ == "__main__":
    unittest.main()
