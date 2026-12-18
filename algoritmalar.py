"""
Graf algoritmaları: BFS en kısa yol, derece (merkezi düğümler),
bağlantılı bileşenler ve en benzer akademisyenler.
"""

from collections import deque


def _kisi(x):
    """Düz isim verildiyse ("kisi", isim) düğümüne çevirir."""
    return ("kisi", x) if isinstance(x, str) else x


def en_kisa_yol(g, a, b):
    """Akademisyen–Alan grafında a ile b arasındaki en kısa yol (BFS).

    Ağırlıksız grafta BFS hedefe ilk ulaştığı anda en kısa yolu bulmuş olur.
    Dönüş: [kişi, alan, kişi, alan, ..., kişi] isim listesi; yol yoksa None.
    """
    a, b = _kisi(a), _kisi(b)
    if not g.has_node(a) or not g.has_node(b):
        return None
    if a == b:
        return [a[1]]

    ebeveyn = {a: None}              # düğüm -> BFS ağacında geldiği düğüm
    kuyruk = deque([a])
    while kuyruk:
        u = kuyruk.popleft()
        for v in g.neighbors(u):
            if v in ebeveyn:
                continue
            ebeveyn[v] = u
            if v == b:               # hedefe ulaşıldı: geriye doğru yolu kur
                yol = []
                while v is not None:
                    yol.append(v[1])
                    v = ebeveyn[v]
                return yol[::-1]
            kuyruk.append(v)
    return None                      # bağlantı yok


def yol_metni(yol):
    """['A', 'ML', 'B'] -> 'A → ML → B'"""
    return " → ".join(yol)


def en_cok_alanli_hocalar(g_aa, n=10):
    """Akademisyen–Alan grafında derecesi en yüksek kişiler."""
    liste = [(d[1], g_aa.degree(d)) for d in g_aa.nodes() if d[0] == "kisi"]
    liste.sort(key=lambda x: (-x[1], x[0]))
    return liste[:n]


def en_kalabalik_alanlar(g_aa, n=10):
    """Akademisyen–Alan grafında derecesi en yüksek alanlar."""
    liste = [(d[1], g_aa.degree(d)) for d in g_aa.nodes() if d[0] == "alan"]
    liste.sort(key=lambda x: (-x[1], x[0]))
    return liste[:n]


def bilesenler(g):
    """Bağlantılı bileşenleri BFS ile bulur; büyükten küçüğe sıralı liste."""
    ziyaret = set()
    sonuc = []
    for baslangic in g.nodes():
        if baslangic in ziyaret:
            continue
        grup = []
        ziyaret.add(baslangic)
        kuyruk = deque([baslangic])
        while kuyruk:
            u = kuyruk.popleft()
            grup.append(u)
            for v in g.neighbors(u):
                if v not in ziyaret:
                    ziyaret.add(v)
                    kuyruk.append(v)
        sonuc.append(grup)
    sonuc.sort(key=len, reverse=True)
    return sonuc


def en_benzer(g_benzerlik, ad, k=5):
    """Benzerlik grafında komşular Jaccard değerine göre sıralanır; ilk k döner."""
    d = _kisi(ad)
    if not g_benzerlik.has_node(d):
        return None
    komsular = g_benzerlik.neighbors(d)
    liste = [(v[1], w) for v, w in komsular.items()]
    liste.sort(key=lambda x: (-x[1], x[0]))     # eşitlikte alfabetik
    return liste[:k]
