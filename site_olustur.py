"""
Web arayüzünün verilerini ve görsellerini docs/ klasörüne üretir.

    python site_olustur.py                       # akademisyenler_temiz.json ile
    python site_olustur.py akademisyenler_temiz.csv
    python site_olustur.py --hizli               # PNG / HTML görselleri yeniden çizme

Arayüz docs/ klasöründeki sabit dosyalardan oluşur (index.html, stil.css, uygulama.js).
Böylece GitHub Pages'te sunucu olmadan çalışır ve bilgisayarda index.html'e çift
tıklayınca da açılır. Bu betik şunları üretir:

  docs/veri.js         Akademisyenler, alanlar, üniversiteler ve Python'da önceden
                       hesaplanan sonuçlar (topluluklar, bileşenler, nadir alanlar,
                       üniversite benzerlikleri, alan hiyerarşisi, performans ölçümü,
                       veri okuma raporu).
  docs/gorseller/      Matplotlib çizimleri (genel görünümler, her üniversitenin
                       çevresi, kalabalık alanların ve örnek kişilerin çevresi,
                       topluluklar, performans grafiği).
  docs/etkilesimli/    Bonus: vis-network ile etkileşimli graflar (HTML).

Kullanıcının girdiği değere bağlı sorgular (en kısa yol, en benzer kişiler,
danışman önerisi, işbirliği önerisi) tarayıcıda, buradaki fonksiyonların
JavaScript karşılıklarıyla hesaplanır (docs/uygulama.js).
"""

import json
import os
import sys
import time

from ag import AkademikAg
from algoritmalar import bilesenler
from data import veri_oku
from hiyerarsi import ANAHTAR_KELIMELER, KOK, UST, AlanHiyerarsisi
from normalizasyon import alan_anahtari, alanlari_normalize_et
import sorgular as S

KOK_KLASOR = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(KOK_KLASOR, "docs")
GORSEL = os.path.join(DOCS, "gorseller")
ETKILESIMLI = os.path.join(DOCS, "etkilesimli")


def dosya_adi(*parcalar):
    """Türkçe karakterleri ve boşlukları dosya adına uygun hale getirir."""
    tablo = str.maketrans("çğıöşüÇĞİÖŞÜâîÂÎ", "cgiosuCGIOSUaiAI")
    metin = "_".join(parcalar).translate(tablo)
    temiz = "".join(c if c.isalnum() else "_" for c in metin)
    return "_".join(filter(None, temiz.split("_")))[:80]


# ================================================================ veri.js
def veri_raporu(yol):
    """Veri okuma raporu: geçerli/hatalı satırlar ve alan normalizasyonu."""
    akademisyenler, hatalar = veri_oku(yol, normalize=False, sessiz=True)
    toplam = len(akademisyenler) + len(hatalar)
    norm = alanlari_normalize_et(akademisyenler) if akademisyenler else None
    return {
        "dosya": os.path.basename(yol),
        "toplam": toplam,
        "gecerli": len(akademisyenler),
        "hatalar": [{"satir": n, "sebep": s} for n, s in hatalar],
        "normalizasyon": norm and {
            "once": norm["once"], "sonra": norm["sonra"],
            "birlesenler": [{"ad": a, "yazimlar": y} for a, y in sorted(norm["birlesenler"].items())],
        },
    }


def veri_uret(ag, H, yol, performans_satirlari):
    alanlar = ag.alanlar
    ai = {a: i for i, a in enumerate(alanlar)}
    unis = sorted(ag.universiteler)
    ui = {u: i for i, u in enumerate(unis)}
    kisiler = sorted(ag.akademisyenler, key=lambda h: h.ad)
    ki = {h.ad: i for i, h in enumerate(kisiler)}

    # bağlantılı bileşenler (benzerlik grafı, BFS)
    gruplar = bilesenler(ag.g_benzerlik)

    # topluluklar (Louvain, networkx gerekir)
    try:
        from topluluk import topluluk_ozeti, topluluklari_bul
        liste, mod = topluluklari_bul(ag)
        topluluk = {
            "modulerlik": mod, "ozet": topluluk_ozeti(liste),
            "liste": [{"boyut": t["boyut"], "uni_sayisi": t["uni_sayisi"],
                       "baskin_uni": ui[t["baskin_uni"]], "baskin_pay": t["baskin_pay"],
                       "ust_alanlar": [[ai[a], n] for a, n in t["ust_alanlar"]],
                       "uyeler": [ki[a] for a in t["uyeler"]]} for t in liste],
        }
    except ModuleNotFoundError as e:
        print(f"  [uyarı] topluluk tespiti atlandı: '{e.name}' kurulu değil")
        topluluk = None

    # alan hiyerarşisi
    def dugum(kat):
        return {"ad": kat,
                "alanlar": sorted(ai[a] for a in H.dogrudan.get(kat, set())),
                "cocuklar": [dugum(c) for c in sorted(k for k, u in UST.items() if u == kat)]}

    hiyerarsi = {
        "agac": dugum(KOK),
        "kategoriler": H.kategoriler(),
        # kategoriye ve alt kategorilerine düşen alanlar (danışman önerisi için)
        "kategori_alanlari": {k: sorted(ai[a] for a in H.kategori_alanlari(k)) for k in H.kategoriler()},
        "anahtar_kelimeler": {k: [x.strip() for x in v] for k, v in ANAHTAR_KELIMELER.items()},
        "siniflanmayan": len(H.siniflanmayan),
    }

    # üniversite çiftleri (Jaccard + kosinüs), hepsi
    ciftler = [[ui[a], ui[b], j, k, o] for a, b, j, k, o in S.benzer_universiteler(ag, 10 ** 6)]

    nadir = {str(k): [[ai[a], [ui[u] for u in us], n] for a, us, n in v]
             for k, v in S.nadir_alanlar(ag).items()}

    # gorseller klasöründe bulunan çizimler
    var = set(os.listdir(GORSEL)) if os.path.isdir(GORSEL) else set()
    def png(ad):
        return ad + ".png" if ad + ".png" in var else None

    return {
        "olusturma": time.strftime("%d.%m.%Y %H:%M"),
        "kaynak": os.path.basename(yol),
        "alanlar": alanlar,
        "alan_anahtar": [alan_anahtari(a) for a in alanlar],
        "universiteler": unis,
        "kisiler": [[h.ad, h.unvan, ui[h.universite], sorted(ai[a] for a in h.alanlar)] for h in kisiler],
        "ozet": ag.ozet(),
        "bilesenler": [sorted(ki[d[1]] for d in g) for g in gruplar],
        "topluluk": topluluk,
        "hiyerarsi": hiyerarsi,
        "uni_ciftleri": ciftler,
        "nadir": nadir,
        "performans": performans_satirlari,
        "rapor": veri_raporu(yol),
        "bozuk_ornek": veri_raporu(os.path.join(KOK_KLASOR, "bozuk_ornek.json"))
                       if os.path.exists(os.path.join(KOK_KLASOR, "bozuk_ornek.json")) else None,
        "gorseller": {
            "kisi": {ki[h.ad]: png(dosya_adi("kisi", h.ad)) for h in kisiler if png(dosya_adi("kisi", h.ad))},
            "alan": {ai[a]: png(dosya_adi("alan", a)) for a in alanlar if png(dosya_adi("alan", a))},
            "uni": {ui[u]: png(dosya_adi("uni", u)) for u in unis if png(dosya_adi("uni", u))},
            "genel": [g for g in GENEL_CIZIMLER if g[0] in var],
        },
        "etkilesimli": [e for e in ETKILESIMLI_GRAFLAR
                        if os.path.exists(os.path.join(ETKILESIMLI, e[0]))],
    }


# ================================================================ görseller
GENEL_CIZIMLER = [   # (dosya, başlık, açıklama)
    ("genel_akademisyen_alan.png", "Akademisyen–Alan grafı", "Kişiler ve çalıştıkları alanlar. En yüksek dereceli düğümler etiketli."),
    ("genel_benzerlik.png", "Akademisyen benzerlik grafı", "Kenar ağırlığı Jaccard benzerliği."),
    ("genel_alan.png", "Alan grafı", "Aynı kişide birlikte görülen alanlar bağlı."),
    ("genel_universite_alan.png", "Üniversite–Alan grafı", "Kenar ağırlığı o üniversitede o alanda çalışan kişi sayısı."),
    ("topluluklar.png", "Louvain toplulukları", "Benzerlik grafı, her topluluk ayrı renkte."),
    ("performans.png", "Performans ölçümü", "Tüm çiftler ve inverted index yöntemlerinin süreleri."),
]

ETKILESIMLI_GRAFLAR = [   # (dosya, başlık, açıklama)
    ("akademisyen_alan.html", "Akademisyen–Alan grafı", "Bütün kişiler ve alanlar."),
    ("universite_alan.html", "Üniversite–Alan grafı", "Bütün üniversiteler ve alanlar."),
    ("benzerlik_04.html", "Benzerlik grafı (Jaccard ≥ 0,4)", "Kenar sayısı eşikle azaltıldı."),
    ("benzerlik_06.html", "Benzerlik grafı (Jaccard ≥ 0,6)", "Yalnızca çok benzer kişiler."),
]


def gorselleri_uret(ag, topluluk_var):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import gorsel as G
    from etkilesimli import etkilesimli_html

    os.makedirs(GORSEL, exist_ok=True)
    os.makedirs(ETKILESIMLI, exist_ok=True)
    for f in os.listdir(GORSEL):              # eski çizimleri temizle
        if f.endswith(".png"):
            os.remove(os.path.join(GORSEL, f))

    def yol(ad):
        return os.path.join(GORSEL, ad)

    print("  genel görünümler…")
    G.genel_gorunum(ag.g_aa, "Akademisyen–Alan grafı", yol("genel_akademisyen_alan.png"))
    G.genel_gorunum(ag.g_benzerlik, "Akademisyen benzerlik grafı", yol("genel_benzerlik.png"))
    G.genel_gorunum(ag.g_alan, "Alan grafı", yol("genel_alan.png"))
    G.genel_gorunum(ag.g_ua, "Üniversite–Alan grafı", yol("genel_universite_alan.png"))
    plt.close("all")

    if topluluk_var:
        from topluluk import topluluk_cizimi, topluluklari_bul
        topluluk_cizimi(ag, topluluklari_bul(ag)[0], yol("topluluklar.png"))

    print(f"  {len(ag.universiteler)} üniversitenin çevresi…")
    for u in ag.universiteler:
        G.universite_cevresi(ag, u, yol(dosya_adi("uni", u) + ".png"))
        plt.close("all")

    # 766 alanın ve 684 kişinin hepsini PNG yapmak depoyu çok büyütür; arayüz bunlar için
    # kendi SVG çizimini gösterir. PNG yalnızca en kalabalık alanlar ve en çok alanlı kişiler için.
    from algoritmalar import en_cok_alanli_hocalar, en_kalabalik_alanlar
    print("  kalabalık alanların ve örnek kişilerin çevresi…")
    for a, _ in en_kalabalik_alanlar(ag.g_aa, 25):
        G.alan_cevresi(ag, a, yol(dosya_adi("alan", a) + ".png"))
        plt.close("all")
    kisiler = [a for a, _ in en_cok_alanli_hocalar(ag.g_aa, 20)] + ["Aykut Erdem", "Attila Gürsoy"]
    for a in dict.fromkeys(kisiler):
        if a in ag.kisiler:
            G.kisi_cevresi(ag, a, yol(dosya_adi("kisi", a) + ".png"))
            plt.close("all")

    print("  etkileşimli graflar…")
    etkilesimli_html(ag, ag.g_aa, os.path.join(ETKILESIMLI, "akademisyen_alan.html"), "Akademisyen–Alan grafı")
    etkilesimli_html(ag, ag.g_ua, os.path.join(ETKILESIMLI, "universite_alan.html"), "Üniversite–Alan grafı")
    etkilesimli_html(ag, ag.g_benzerlik, os.path.join(ETKILESIMLI, "benzerlik_04.html"),
                     "Benzerlik grafı (Jaccard ≥ 0.4)", 0.4)
    etkilesimli_html(ag, ag.g_benzerlik, os.path.join(ETKILESIMLI, "benzerlik_06.html"),
                     "Benzerlik grafı (Jaccard ≥ 0.6)", 0.6)


# ================================================================ ana akış
def olustur(yol, gorseller=True):
    akademisyenler, _ = veri_oku(yol)
    if not akademisyenler:
        print("Geçerli kayıt yok, site oluşturulamadı.")
        return False
    print("Graflar kuruluyor…")
    ag = AkademikAg(akademisyenler)
    H = AlanHiyerarsisi(ag.alanlar)

    try:
        import networkx  # noqa: F401
        topluluk_var = True
    except ModuleNotFoundError:
        topluluk_var = False

    print("Performans ölçülüyor…")
    from performans import grafik_kaydet, olcum_yap
    satirlar = olcum_yap(ag.akademisyenler, yazdir=False)

    if gorseller:
        print("Görseller çiziliyor…")
        try:
            gorselleri_uret(ag, topluluk_var)
            grafik_kaydet(satirlar, os.path.join(GORSEL, "performans.png"))
        except ModuleNotFoundError as e:
            print(f"  [uyarı] görseller atlandı: '{e.name}' kurulu değil (pip install {e.name})")

    print("veri.js yazılıyor…")
    veri = veri_uret(ag, H, yol, satirlar)
    os.makedirs(DOCS, exist_ok=True)
    with open(os.path.join(DOCS, "veri.js"), "w", encoding="utf-8") as f:
        f.write("// site_olustur.py tarafından üretildi; elle değiştirmeyin.\n")
        f.write("window.VERI = ")
        json.dump(veri, f, ensure_ascii=False, separators=(",", ":"))
        f.write(";\n")
    print(f"Site hazır: {os.path.join(DOCS, 'index.html')}")
    return True


if __name__ == "__main__":
    argumanlar = [a for a in sys.argv[1:] if not a.startswith("--")]
    yol = argumanlar[0] if argumanlar else "akademisyenler_temiz.json"
    sys.exit(0 if olustur(yol, gorseller="--hizli" not in sys.argv) else 1)
