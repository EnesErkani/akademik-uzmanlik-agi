"""
Bonus: Topluluk tespiti.

Akademisyen benzerlik grafında NetworkX'in Louvain algoritmasıyla (kenar
ağırlığı = Jaccard) topluluklar bulunur. Her topluluk için kaç farklı
üniversiteden kişi olduğu ve en kalabalık üniversitenin payı hesaplanır:
pay düşükse topluluk üniversite sınırlarını aşıyor demektir.
"""

from collections import Counter

import networkx as nx
from networkx.algorithms import community as nx_comm

from gorsel import nx_cevir


def topluluklari_bul(ag, tohum=42, en_az_boyut=3):
    """Dönüş: (topluluk_listesi, modülerlik)

    topluluk_listesi elemanı:
      {boyut, uni_sayisi, baskin_uni, baskin_pay, ust_alanlar, uyeler}
    """
    G = nx_cevir(ag.g_benzerlik)
    G.remove_nodes_from([d for d in list(G) if G.degree(d) == 0])
    gruplar = nx_comm.louvain_communities(G, weight="weight", seed=tohum)
    modulerlik = nx_comm.modularity(G, gruplar, weight="weight")

    sonuc = []
    for grup in gruplar:
        if len(grup) < en_az_boyut:
            continue
        uyeler = sorted(d[1] for d in grup)
        unis = Counter(ag.kisiler[a].universite for a in uyeler)
        alanlar = Counter(al for a in uyeler for al in ag.kisiler[a].alanlar)
        baskin, adet = unis.most_common(1)[0]
        sonuc.append({
            "boyut": len(uyeler),
            "uni_sayisi": len(unis),
            "baskin_uni": baskin,
            "baskin_pay": adet / len(uyeler),
            "ust_alanlar": alanlar.most_common(3),
            "uyeler": uyeler,
        })
    sonuc.sort(key=lambda t: -t["boyut"])
    return sonuc, modulerlik


def topluluk_ozeti(topluluklar):
    """Toplulukların üniversite sınırlarını aşıp aşmadığına dair özet sayılar."""
    if not topluluklar:
        return {}
    asan = [t for t in topluluklar if t["uni_sayisi"] > 1]
    return {
        "topluluk": len(topluluklar),
        "birden_cok_uni": len(asan),
        "ort_uni_sayisi": sum(t["uni_sayisi"] for t in topluluklar) / len(topluluklar),
        "ort_baskin_pay": sum(t["baskin_pay"] for t in topluluklar) / len(topluluklar),
    }


def topluluk_cizimi(ag, topluluklar, dosya):
    """Benzerlik grafını topluluklara göre renklendirerek çizer."""
    import matplotlib.pyplot as plt
    from gorsel import genel_gorunum

    renk_haritasi = plt.get_cmap("tab20")
    hangi = {}
    for i, t in enumerate(topluluklar):
        for a in t["uyeler"]:
            hangi[("kisi", a)] = i
    G = nx_cevir(ag.g_benzerlik)
    G.remove_nodes_from([d for d in list(G) if G.degree(d) == 0])
    renkler = [renk_haritasi(hangi[d] % 20) if d in hangi else (0.8, 0.8, 0.8, 1) for d in G]
    return genel_gorunum(ag.g_benzerlik, "Benzerlik grafı — Louvain toplulukları",
                         dosya, etiket_sayisi=0, renkler=renkler)
