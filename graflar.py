"""
Aynı akademisyen listesinden dört farklı graf kurar (proje tanımı, Bölüm 3).

Düğümler (tür, ad) biçiminde tuple'dır; böylece aynı ada sahip bir alan ile
bir üniversite ya da kişi birbirine karışmaz:
    ("kisi", "Ayşe Yılmaz"), ("alan", "Machine Learning"), ("uni", "Koç Üniversitesi")
"""

from graph import Graph


def jaccard(a, b):
    """İki kümenin Jaccard benzerliği: |A ∩ B| / |A ∪ B|."""
    ortak = len(a & b)
    if ortak == 0:
        return 0.0
    return ortak / (len(a) + len(b) - ortak)


def akademisyen_alan_grafi(akademisyenler):
    """Akademisyen–Alan grafı: kişi, çalıştığı her alana bağlanır (ağırlıksız)."""
    g = Graph()
    for h in akademisyenler:
        g.add_node(("kisi", h.ad))
        for alan in h.alanlar:
            g.add_edge(("kisi", h.ad), ("alan", alan))
    return g


def ortak_alan_sayilari(akademisyenler):
    """Inverted index ile en az bir ortak alanı olan çiftlerin ortak alan sayısı.

    alan -> [o alanda çalışan hocalar] sözlüğü kurulur; her alan için bu
    listedeki her çiftin sayacı bir artırılır. Hiç ortak alanı olmayan çiftlere
    hiç bakılmaz, tüm çiftleri karşılaştırmaktan bu yüzden hızlıdır.
    Dönüş: {(ad1, ad2): ortak_alan_sayisi}  (ad1 < ad2)
    """
    alan_hocalar = {}
    for h in akademisyenler:
        for alan in h.alanlar:
            alan_hocalar.setdefault(alan, []).append(h.ad)

    ortak = {}
    for hocalar in alan_hocalar.values():
        for i in range(len(hocalar)):
            for j in range(i + 1, len(hocalar)):
                a, b = hocalar[i], hocalar[j]
                cift = (a, b) if a < b else (b, a)
                ortak[cift] = ortak.get(cift, 0) + 1
    return ortak


def benzerlik_grafi(akademisyenler):
    """Akademisyen benzerlik grafı: kenar ağırlığı Jaccard benzerliğidir.

    Jaccard = ortak / (A'nın alan sayısı + B'nin alan sayısı − ortak)
    Ortak alanı olmayan kişiler de düğüm olarak eklenir (yalnız düğüm).
    """
    g = Graph()
    alan_sayisi = {}
    for h in akademisyenler:
        g.add_node(("kisi", h.ad))
        alan_sayisi[h.ad] = len(h.alanlar)

    for (a, b), ortak in ortak_alan_sayilari(akademisyenler).items():
        benzerlik = ortak / (alan_sayisi[a] + alan_sayisi[b] - ortak)
        g.add_edge(("kisi", a), ("kisi", b), benzerlik)
    return g


def alan_grafi(akademisyenler):
    """Alan grafı: aynı kişide birlikte görülen iki alan bağlanır.

    Ağırlık = iki alanın birlikte görüldüğü akademisyen sayısı.
    """
    g = Graph()
    for h in akademisyenler:
        alanlar = sorted(h.alanlar)
        for alan in alanlar:
            g.add_node(("alan", alan))
        for i in range(len(alanlar)):
            for j in range(i + 1, len(alanlar)):
                g.add_edge(("alan", alanlar[i]), ("alan", alanlar[j]), 1)
    return g


def universite_alan_grafi(akademisyenler):
    """Üniversite–Alan grafı: ağırlık = o üniversitede o alanda çalışan kişi sayısı."""
    g = Graph()
    for h in akademisyenler:
        g.add_node(("uni", h.universite))
        for alan in h.alanlar:
            g.add_edge(("uni", h.universite), ("alan", alan), 1)
    return g
