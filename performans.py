"""
Performans ölçümü (proje tanımı 4.4).

Benzerlik hesabı iki yöntemle yapılır ve süreleri time modülüyle ölçülür:
  (a) Tüm çiftler:     n kişi için n(n-1)/2 çiftin hepsi karşılaştırılır.  O(n²)
  (b) Inverted index:  alan -> [hocalar] sözlüğü kurulur, yalnızca en az bir
                       ortak alanı olan çiftlere bakılır.
İki yöntemin aynı sonucu verdiği de kontrol edilir.

Çalıştırma:  python performans.py [veri_dosyası]
"""

import random
import time

from graflar import ortak_alan_sayilari
from models import Akademisyen


def tum_ciftler_yontemi(akademisyenler):
    """(a) Bütün çiftleri karşılaştırır. Dönüş: {(ad1, ad2): jaccard}"""
    sonuc = {}
    n = len(akademisyenler)
    for i in range(n):
        a = akademisyenler[i]
        for j in range(i + 1, n):
            b = akademisyenler[j]
            ortak = len(a.alanlar & b.alanlar)
            if ortak:
                cift = (a.ad, b.ad) if a.ad < b.ad else (b.ad, a.ad)
                sonuc[cift] = ortak / (len(a.alanlar) + len(b.alanlar) - ortak)
    return sonuc


def inverted_index_yontemi(akademisyenler):
    """(b) Inverted index ile yalnızca ortak alanı olan çiftler. Dönüş: {(ad1, ad2): jaccard}"""
    alan_sayisi = {h.ad: len(h.alanlar) for h in akademisyenler}
    return {
        (a, b): ortak / (alan_sayisi[a] + alan_sayisi[b] - ortak)
        for (a, b), ortak in ortak_alan_sayilari(akademisyenler).items()
    }


def sure_olc(fonksiyon, veri, tekrar=3):
    """Fonksiyonu `tekrar` kez çalıştırır; en kısa süreyi (saniye) ve sonucu döndürür.
    En kısa süre, işletim sisteminin araya girmesinden en az etkilenen ölçümdür."""
    en_iyi, sonuc = float("inf"), None
    for _ in range(tekrar):
        bas = time.perf_counter()
        sonuc = fonksiyon(veri)
        en_iyi = min(en_iyi, time.perf_counter() - bas)
    return en_iyi, sonuc


def _sentetik_genislet(akademisyenler, carpan, tohum=42):
    """Büyük n'leri denemek için veriyi `carpan` katına çıkarır.

    Kopya kişiler yeni adla eklenir; alanlarının biri rastgele başka bir alanla
    değiştirilir ki kopyalar birebir aynı olmasın. (Sentetik ölçüm, raporda
    gerçek veriden ayrı gösterilmelidir.)
    """
    rnd = random.Random(tohum)
    tum_alanlar = sorted({a for h in akademisyenler for a in h.alanlar})
    sonuc = list(akademisyenler)
    for k in range(1, carpan):
        for h in akademisyenler:
            alanlar = set(h.alanlar)
            if len(alanlar) > 1:
                alanlar.discard(rnd.choice(sorted(alanlar)))
                alanlar.add(rnd.choice(tum_alanlar))
            sonuc.append(Akademisyen(f"{h.ad} #{k}", h.unvan, h.universite, alanlar))
    return sonuc


def olcum_yap(akademisyenler, boyutlar=None, sentetik_carpanlar=(2, 4), tekrar=3, yazdir=True):
    """Farklı n değerleri için iki yöntemi ölçer, satır listesi döndürür.

    Her satır: {n, kaynak, ciftler_a, ciftler_b, sure_a, sure_b, hizlanma, ayni}
    """
    n_toplam = len(akademisyenler)
    if boyutlar is None:
        boyutlar = [b for b in (100, 200, 400) if b < n_toplam] + [n_toplam]

    rnd = random.Random(0)
    karisik = akademisyenler[:]
    rnd.shuffle(karisik)                 # alt kümeler tek üniversiteden oluşmasın

    denemeler = [(karisik[:b], "gerçek") for b in boyutlar]
    for c in sentetik_carpanlar:
        denemeler.append((_sentetik_genislet(akademisyenler, c), f"sentetik x{c}"))

    satirlar = []
    if yazdir:
        print(f"{'n':>6} {'veri':<13} {'(a) çift':>10} {'(b) çift':>10} "
              f"{'(a) süre sn':>12} {'(b) süre sn':>12} {'hızlanma':>9}  sonuç aynı mı")
    for veri, kaynak in denemeler:
        n = len(veri)
        sure_a, sonuc_a = sure_olc(tum_ciftler_yontemi, veri, tekrar)
        sure_b, sonuc_b = sure_olc(inverted_index_yontemi, veri, tekrar)
        ayni = sonuc_a.keys() == sonuc_b.keys() and all(
            abs(sonuc_a[k] - sonuc_b[k]) < 1e-12 for k in sonuc_a)
        satir = {
            "n": n, "kaynak": kaynak,
            "ciftler_a": n * (n - 1) // 2,     # (a)'nın karşılaştırdığı çift sayısı
            "ciftler_b": len(sonuc_b),         # (b)'nin karşılaştırdığı (ortak alanlı) çift
            "sure_a": sure_a, "sure_b": sure_b,
            "hizlanma": sure_a / sure_b if sure_b else float("inf"),
            "ayni": ayni,
        }
        satirlar.append(satir)
        if yazdir:
            print(f"{n:>6} {kaynak:<13} {satir['ciftler_a']:>10} {satir['ciftler_b']:>10} "
                  f"{sure_a:>12.4f} {sure_b:>12.4f} {satir['hizlanma']:>8.1f}x  "
                  f"{'evet' if ayni else 'HAYIR'}")
    return satirlar


def grafik_kaydet(satirlar, dosya="cikti/performans.png"):
    """Ölçüm sonuçlarını n'ye göre çizgi grafiği olarak kaydeder."""
    import os
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    os.makedirs(os.path.dirname(dosya) or ".", exist_ok=True)
    n = [s["n"] for s in satirlar]
    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.plot(n, [s["sure_a"] for s in satirlar], "o-", color="#c0392b", label="(a) Tüm çiftler")
    ax.plot(n, [s["sure_b"] for s in satirlar], "o-", color="#2471a3", label="(b) Inverted index")
    ax.set_xlabel("Akademisyen sayısı (n)")
    ax.set_ylabel("Süre (saniye)")
    ax.set_title("Benzerlik hesabı: çalışma süresi")
    ax.grid(alpha=0.3)
    ax.legend()
    gercek_son = max((s["n"] for s in satirlar if s["kaynak"] == "gerçek"), default=None)
    if gercek_son:
        ax.axvline(gercek_son, color="gray", ls="--", lw=0.8)
        ax.text(gercek_son, ax.get_ylim()[1] * 0.95, "  gerçek veri | sentetik →",
                fontsize=8, color="gray", va="top")
    fig.tight_layout()
    fig.savefig(dosya, dpi=150)
    plt.close(fig)
    return dosya


if __name__ == "__main__":
    import sys
    from data import veri_oku
    yol = sys.argv[1] if len(sys.argv) > 1 else "akademisyenler_temiz.json"
    liste, _ = veri_oku(yol)
    if liste:
        print()
        satirlar = olcum_yap(liste)
        print("\nGrafik:", grafik_kaydet(satirlar))
