"""
Görselleştirme (proje tanımı 4.5): NetworkX + Matplotlib.

  genel_gorunum()  : bir grafın tamamı, düğüm boyutu dereceye göre
  kisi_cevresi()   : bir akademisyenin alanları ve o alanlardaki en benzer kişiler
  alan_cevresi()   : bir alanda çalışanlar (üniversiteye göre renkli) + ilişkili alanlar
  universite_cevresi(): bir üniversitenin en güçlü alanları (kenar kalınlığı = kişi sayısı)

Hesaplar kendi Graph sınıfımızla yapılır; NetworkX yalnızca çizim (yerleşim)
için kullanılır. Bu yüzden önce bizim grafı NetworkX grafına çeviriyoruz.
Resimler `cikti/` klasörüne PNG olarak kaydedilir.
"""

import os

import matplotlib
matplotlib.use("Agg")                    # ekran gerektirmeden dosyaya çiz
import matplotlib.pyplot as plt
import networkx as nx

CIKTI = "cikti"
RENK = {"kisi": "#2e86c1", "alan": "#e67e22", "uni": "#27ae60"}


def nx_cevir(g, dugumler=None):
    """Kendi Graph nesnemizi networkx.Graph'a çevirir (isteğe bağlı alt küme)."""
    G = nx.Graph()
    secili = set(dugumler) if dugumler is not None else None
    for u in g.nodes():
        if secili is None or u in secili:
            G.add_node(u)
    for u, v, w in g.edges():
        if secili is None or (u in secili and v in secili):
            G.add_edge(u, v, weight=w)
    return G


def _kaydet(fig, dosya):
    os.makedirs(os.path.dirname(dosya) or ".", exist_ok=True)
    fig.savefig(dosya, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return dosya


def _kisa(metin, n=28):
    return metin if len(metin) <= n else metin[: n - 1] + "…"


# ------------------------------------------------------------------ genel görünüm
def genel_gorunum(g, baslik, dosya, etiket_sayisi=15, renkler=None, tohum=42):
    """Grafın tamamını çizer. Düğüm boyutu dereceyle orantılıdır; en yüksek
    dereceli `etiket_sayisi` düğümün adı yazılır. Yalnız (derecesi 0) düğümler
    kalabalık yapmasın diye çizilmez."""
    G = nx_cevir(g)
    G.remove_nodes_from([d for d in list(G) if G.degree(d) == 0])
    if len(G) == 0:
        return None
    derece = dict(G.degree())
    en_buyuk = max(derece.values())
    pos = nx.spring_layout(G, k=1.5 / max(len(G), 1) ** 0.5, iterations=60, seed=tohum)

    fig, ax = plt.subplots(figsize=(13, 10))
    nx.draw_networkx_edges(G, pos, ax=ax, alpha=0.06, width=0.4)
    if renkler is None:
        renkler = [RENK.get(d[0], "#888") for d in G]
    nx.draw_networkx_nodes(G, pos, ax=ax, node_color=renkler, linewidths=0, alpha=0.85,
                           node_size=[8 + 400 * derece[d] / en_buyuk for d in G])
    onemli = sorted(G, key=lambda d: -derece[d])[:etiket_sayisi]
    nx.draw_networkx_labels(G, pos, ax=ax, font_size=7,
                            labels={d: _kisa(d[1]) for d in onemli})
    turler = sorted({d[0] for d in G})
    if renkler is None or len(set(map(str, renkler))) <= 3:
        adlar = {"kisi": "akademisyen", "alan": "alan", "uni": "üniversite"}
        for t in turler:
            ax.scatter([], [], color=RENK.get(t, "#888"), label=adlar.get(t, t), s=40)
        ax.legend(loc="lower left", frameon=False)
    ax.set_title(f"{baslik}  —  {len(G)} düğüm, {G.number_of_edges()} kenar "
                 f"(düğüm boyutu = derece)", fontsize=12)
    ax.axis("off")
    return _kaydet(fig, dosya)


# ------------------------------------------------------------------ alt graflar
def kisi_cevresi(ag, ad, dosya, kisi_basina=4):
    """Akademisyen → alanları → her alanda kendisine en benzer `kisi_basina` kişi."""
    merkez = ("kisi", ad)
    benzerlik = ag.g_benzerlik.neighbors(merkez)
    G = nx.Graph()
    G.add_node(merkez)
    for alan in ag.g_aa.neighbors(merkez):
        G.add_edge(merkez, alan)
        digerleri = [k for k in ag.g_aa.neighbors(alan) if k != merkez]
        digerleri.sort(key=lambda k: (-benzerlik.get(k, 0), k[1]))
        for k in digerleri[:kisi_basina]:
            G.add_edge(alan, k)

    pos = nx.spring_layout(G, seed=7, k=0.9)
    fig, ax = plt.subplots(figsize=(12, 9))
    nx.draw_networkx_edges(G, pos, ax=ax, alpha=0.4)
    renk = ["#c0392b" if d == merkez else RENK[d[0]] for d in G]
    boyut = [1400 if d == merkez else (600 if d[0] == "alan" else 250) for d in G]
    nx.draw_networkx_nodes(G, pos, ax=ax, node_color=renk, node_size=boyut, alpha=0.9)
    etiket = {}
    for d in G:
        if d[0] == "kisi" and d != merkez:
            etiket[d] = f"{d[1]}\n{ag.kisiler[d[1]].universite}\nJ={benzerlik.get(d, 0):.2f}"
        else:
            etiket[d] = _kisa(d[1], 34)
    nx.draw_networkx_labels(G, pos, labels=etiket, ax=ax, font_size=7)
    ax.set_title(f"{ad} ({ag.kisiler[ad].universite}) — alanları ve her alandaki en benzer "
                 f"{kisi_basina} kişi (J = Jaccard)", fontsize=11)
    ax.axis("off")
    return _kaydet(fig, dosya)


def alan_cevresi(ag, alan, dosya, en_fazla_kisi=40, iliskili_alan=8):
    """Bir alanda çalışanlar (üniversiteye göre renk) + en sık birlikte görüldüğü alanlar."""
    merkez = ("alan", alan)
    kisiler = sorted(ag.g_aa.neighbors(merkez))[:en_fazla_kisi]
    iliskili = sorted(ag.g_alan.neighbors(merkez).items(), key=lambda x: (-x[1], x[0][1]))
    iliskili = iliskili[:iliskili_alan]

    G = nx.Graph()
    G.add_node(merkez)
    for k in kisiler:
        G.add_edge(merkez, k, tur="calisir")
    for a, w in iliskili:
        G.add_edge(merkez, a, tur="iliskili", weight=w)

    unis = sorted({ag.kisiler[k[1]].universite for k in kisiler})
    palet = plt.get_cmap("tab20")
    uni_renk = {u: palet(i % 20) for i, u in enumerate(unis)}

    pos = nx.spring_layout(G, seed=3, k=0.8)
    fig, ax = plt.subplots(figsize=(13, 9))
    e_calisir = [(u, v) for u, v, d in G.edges(data=True) if d["tur"] == "calisir"]
    e_iliskili = [(u, v) for u, v, d in G.edges(data=True) if d["tur"] == "iliskili"]
    nx.draw_networkx_edges(G, pos, edgelist=e_calisir, ax=ax, alpha=0.3)
    nx.draw_networkx_edges(G, pos, edgelist=e_iliskili, ax=ax, style="dashed",
                           edge_color=RENK["alan"],
                           width=[1 + G[u][v]["weight"] for u, v in e_iliskili])
    for d in G:
        if d == merkez:
            renk, boyut = "#c0392b", 1500
        elif d[0] == "alan":
            renk, boyut = RENK["alan"], 500
        else:
            renk, boyut = uni_renk[ag.kisiler[d[1]].universite], 200
        sekil = "s" if d[0] == "alan" and d != merkez else "o"     # kare = ilişkili alan
        nx.draw_networkx_nodes(G, pos, nodelist=[d], node_color=[renk], node_size=boyut,
                               node_shape=sekil, edgecolors="black" if sekil == "s" else None, ax=ax)
    nx.draw_networkx_labels(G, pos, ax=ax, font_size=7,
                            labels={d: _kisa(d[1], 30) for d in G})
    for u in unis[:20]:
        ax.scatter([], [], color=uni_renk[u], label=u, s=40)
    ax.legend(loc="lower left", fontsize=6, frameon=False, ncol=2)
    toplam = ag.g_aa.degree(merkez)
    ax.set_title(f"{alan} — {toplam} akademisyen"
                 f"{f' (ilk {en_fazla_kisi} gösteriliyor)' if toplam > en_fazla_kisi else ''}; "
                 f"kare + kesikli çizgi: en sık birlikte görülen alanlar", fontsize=11)
    ax.axis("off")
    return _kaydet(fig, dosya)


def universite_cevresi(ag, uni, dosya, alan_sayisi=15):
    """Üniversite ve en çok akademisyen barındıran alanları; kenar kalınlığı = kişi sayısı."""
    merkez = ("uni", uni)
    alanlar = sorted(ag.g_ua.neighbors(merkez).items(), key=lambda x: (-x[1], x[0][1]))
    alanlar = alanlar[:alan_sayisi]
    G = nx.Graph()
    G.add_node(merkez)
    for a, w in alanlar:
        G.add_edge(merkez, a, weight=w)

    pos = nx.shell_layout(G, [[merkez], [a for a, _ in alanlar]])   # yıldız düzeni
    en_buyuk = max((w for _, w in alanlar), default=1)
    fig, ax = plt.subplots(figsize=(11, 8))
    nx.draw_networkx_edges(G, pos, ax=ax, alpha=0.6, edge_color=RENK["uni"],
                           width=[1 + 6 * G[u][v]["weight"] / en_buyuk for u, v in G.edges()])
    nx.draw_networkx_edge_labels(G, pos, ax=ax, font_size=7,
                                 edge_labels={(u, v): G[u][v]["weight"] for u, v in G.edges()})
    nx.draw_networkx_nodes(G, pos, ax=ax, node_color=[RENK[d[0]] for d in G],
                           node_size=[1600 if d == merkez else 300 + 900 * G[merkez][d]["weight"] / en_buyuk
                                      for d in G])
    nx.draw_networkx_labels(G, pos, ax=ax, font_size=7, labels={d: _kisa(d[1], 34) for d in G})
    ax.margins(0.18)
    ax.set_title(f"{uni} — {len(ag.universiteler[uni])} akademisyen; en güçlü {len(alanlar)} alan "
                 f"(kenar etiketi = o alandaki kişi sayısı)", fontsize=11)
    ax.axis("off")
    return _kaydet(fig, dosya)


def dosya_adi(*parcalar):
    """Türkçe karakterli adlardan güvenli dosya adı üretir."""
    tablo = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")
    metin = "_".join(parcalar).translate(tablo)
    temiz = "".join(c if c.isalnum() or c in "-_" else "_" for c in metin)
    return os.path.join(CIKTI, "_".join(filter(None, temiz.split("_")))[:80] + ".png")
