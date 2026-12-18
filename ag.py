"""
AkademikAg: verinin ve dört grafın tek bir nesnede tutulduğu sınıf.

Menü ve sorgular bu nesne üzerinden çalışır. Graflar bir kez kurulur,
sonraki sorgular hazır grafları kullanır.

Ayrıca kullanıcının yazdığı isimleri (büyük/küçük harf, Türkçe karakter,
yarım yazım, ufak yazım hatası) veri içindeki gerçek adlara eşleyen
yardımcıları içerir.
"""

import difflib

from graflar import (akademisyen_alan_grafi, alan_grafi, benzerlik_grafi,
                     universite_alan_grafi)

_TR_KUCUK = str.maketrans({"I": "ı", "İ": "i"})


def tr_kucuk(metin):
    """Türkçeye uygun küçük harf: 'İ' -> 'i', 'I' -> 'ı'."""
    return metin.translate(_TR_KUCUK).lower().strip()


def _sadelestir(metin):
    """Arama için Türkçe karakterleri ASCII'ye indirger ('Gürsoy' ~ 'gursoy')."""
    tablo = str.maketrans("çğıöşüâî", "cgiosuai")
    return " ".join(tr_kucuk(metin).translate(tablo).split())


def eslestir(metin, adaylar, en_fazla=8):
    """Kullanıcı girdisini aday adlarla eşler.

    Dönüş: (kesin_eşleşme veya None, öneri_listesi)
      1. Büyük/küçük harf ve Türkçe karakter farkı gözetmeden tam eşleşme
      2. Girdi adın bir parçasıysa -> öneri listesi (tek aday varsa kesin)
      3. Hiçbiri yoksa difflib ile benzer yazımlar -> öneri listesi
    """
    if not metin or not metin.strip():
        return None, []
    aranan = _sadelestir(metin)
    sozluk = {}
    for a in adaylar:
        sozluk.setdefault(_sadelestir(a), a)

    if aranan in sozluk:
        return sozluk[aranan], []

    parca = sorted(orj for s, orj in sozluk.items() if aranan in s)
    if len(parca) == 1:
        return parca[0], []
    if parca:
        return None, parca[:en_fazla]

    yakin = difflib.get_close_matches(aranan, list(sozluk), n=en_fazla, cutoff=0.6)
    return None, [sozluk[y] for y in yakin]


class AkademikAg:
    """Akademisyen listesi + dört graf + hızlı erişim sözlükleri."""

    def __init__(self, akademisyenler):
        self.akademisyenler = list(akademisyenler)
        self.kisiler = {h.ad: h for h in self.akademisyenler}
        self.universiteler = {}
        for h in self.akademisyenler:
            self.universiteler.setdefault(h.universite, []).append(h)

        self.g_aa = akademisyen_alan_grafi(self.akademisyenler)
        self.g_benzerlik = benzerlik_grafi(self.akademisyenler)
        self.g_alan = alan_grafi(self.akademisyenler)
        self.g_ua = universite_alan_grafi(self.akademisyenler)

        self.alanlar = sorted(d[1] for d in self.g_aa.nodes() if d[0] == "alan")

    # --- isim çözümleme ---
    def kisi_bul(self, metin):
        return eslestir(metin, self.kisiler)

    def alan_bul(self, metin):
        return eslestir(metin, self.alanlar)

    def universite_bul(self, metin):
        """Tam ad, parça ya da kısaltma (ODTÜ, İTÜ, YTÜ ...) ile üniversite arar."""
        kisaltmalar = {}
        for uni in self.universiteler:
            k = "".join(kelime[0] for kelime in _sadelestir(uni).split())
            kisaltmalar.setdefault(k, []).append(uni)
        aranan = _sadelestir(metin or "").replace(".", "")
        if len(kisaltmalar.get(aranan, [])) == 1:
            return kisaltmalar[aranan][0], []
        return eslestir(metin, self.universiteler)

    # --- özet ---
    def ozet(self):
        return {
            "akademisyen": len(self.akademisyenler),
            "universite": len(self.universiteler),
            "alan": len(self.alanlar),
            "aa_dugum": len(self.g_aa), "aa_kenar": len(self.g_aa.edges()),
            "benzerlik_kenar": len(self.g_benzerlik.edges()),
            "alan_kenar": len(self.g_alan.edges()),
            "ua_kenar": len(self.g_ua.edges()),
        }
