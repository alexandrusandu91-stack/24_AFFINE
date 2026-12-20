"""Alfabetele acceptate si conversia litera <-> numar."""

import unicodedata

# Unele texte folosesc s si t cu sedila in loc de virgula dedesubt.
_SEDILA = str.maketrans("şţŞŢ", "șțȘȚ")


class Alfabet:
    """Un alfabet cu m litere; litera de pe pozitia i are codul i."""

    def __init__(self, nume, litere, elimina_diacritice):
        self.nume = nume
        self.litere = litere
        self.m = len(litere)
        self.elimina_diacritice = elimina_diacritice
        self._cod = {litera: i for i, litera in enumerate(litere)}

    def pregateste(self, text):
        """Aduce textul la forma pe care o intelege alfabetul."""
        text = unicodedata.normalize("NFC", text).translate(_SEDILA)
        if self.elimina_diacritice:
            descompus = unicodedata.normalize("NFD", text)
            text = "".join(c for c in descompus if not unicodedata.combining(c))
        return text

    def cod(self, caracter):
        """Codul literei, sau None daca nu face parte din alfabet."""
        return self._cod.get(caracter.upper())

    def litera(self, cod):
        return self.litere[cod % self.m]

    def coduri(self, text):
        """Codurile literelor din text; restul caracterelor se ignora."""
        coduri = (self.cod(c) for c in self.pregateste(text))
        return [x for x in coduri if x is not None]


LATIN26 = Alfabet("latin26", "ABCDEFGHIJKLMNOPQRSTUVWXYZ", True)
ROMAN31 = Alfabet("roman31", "AĂÂBCDEFGHIÎJKLMNOPQRSȘTȚUVWXYZ", False)

ALFABETE = {a.nume: a for a in (LATIN26, ROMAN31)}
