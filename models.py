"""Problemin sınıf modeli."""


class Akademisyen:
    """Bir öğretim üyesi: ad, unvan, üniversite ve çalışma alanları kümesi."""

    def __init__(self, ad, unvan, universite, alanlar):
        self.ad = ad                    # graf düğümünün anahtarı
        self.unvan = unvan              # "Prof. Dr." vb., yoksa ""
        self.universite = universite    # Türkçe üniversite adı
        self.alanlar = set(alanlar)     # küme: tekrarlar kendiliğinden silinir

    def __repr__(self):
        return f"Akademisyen({self.ad!r}, {self.universite!r}, {len(self.alanlar)} alan)"
